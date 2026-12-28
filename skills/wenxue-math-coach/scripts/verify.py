#!/usr/bin/env python3
"""Offline evidence check. One bounded JSON request in, a decision without solutions out."""
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from fractions import Fraction

N = r"[0-9]{1,6}"
F = r"[0-9]{1,4}/[0-9]{1,4}"
D = r"[0-9]{1,6}(?:\.[0-9]{1,5})?"
CN = r"[零一二两三四五六七八九十]{1,3}"
VALUE = rf"-?(?:{F}|{D}%?|{CN}分之{CN}|{CN})"
UNITS = r"(?:平方厘米|平方毫米|平方分米|平方米|厘米|毫米|分米|米|千克|克|元|角|个|本|只|cm|m|kg)"
STOP = r"(?:我)?(?:不想做了?|先不做了?|先不算了?|先停(?:一下)?|到这里|今天先到这里|不做了|不学了|休息一下|停|结束|累了)"
DONE = r"(?:我)?(?:已经)?(?:会了|懂了|明白了|算完了|做完了|知道了|不用再问了?|不想解释了?|不想说了?)"
# Match a request only when the entire turn asks for help. A guess or a
# contradictory equation after "不会" must still be checked as evidence.
HELP = (
    r"(?:我|还|真的|还是|又|完全|有点|仍然|这道?题){0,6}"
    r"(?:不会|不知道|不懂|没懂|不明白|卡住了|换个说法|提示一下|提示|看不懂|听不懂)"
    r"(?:做|算|怎么办|怎么做|怎么算|怎么开始|从哪开始)?(?:这道?题)?(?:了|啊)?"
    r"(?:[,;]?(?:能|能不能|请)?(?:给我|给)?(?:个提示|提示一下|换个说法)(?:吗|吧)?)?[?]?"
)
PAUSE = (
    r"(?:我)?(?:想)?(?:先)?(?:不想(?:再)?(?:做|算|练)了?|不(?:做|算|练)了|休息一下|累了|"
    r"今天(?:就|先)?到这里|到这里|不想继续了)(?:吧)?"
    r"(?:[,;](?:不要再问了?|别问了|谢谢|先休息一下|休息一下))?"
)


def tidy(s):
    s = unicodedata.normalize('NFKC', s).strip()
    if re.search(r"\d\s+\d", s):
        raise ValueError
    return re.sub(r"\s+", "", s).replace("cm^2","平方厘米").replace("cm2","平方厘米").replace(
        "×","*").replace("x","*").replace("X","*").replace("乘以","乘").replace(
        "等于","=").rstrip("。!")

def chinese(s):
    digits = "零一二三四五六七八九"
    s = s.replace("两","二")
    if len(s) == 1 and s in digits:
        return digits.index(s)
    m = re.fullmatch(r"([一二三四五六七八九]?)十([一二三四五六七八九]?)", s)
    if not m:
        raise ValueError
    a, b = m.groups()
    return (digits.index(a) if a else 1)*10 + (digits.index(b) if b else 0)

def number(s):
    if not re.fullmatch(VALUE, s):
        raise ValueError
    if s.startswith("-"):
        return -number(s[1:])
    if "分之" in s:
        d, n = s.split("分之")
        return Fraction(chinese(n), chinese(d))
    if re.fullmatch(CN,s):
        return Fraction(chinese(s))
    if s.endswith("%"):
        return Fraction(s[:-1])/100
    return Fraction(s)

@dataclass(frozen=True)
class Problem:
    topic: str
    x: Fraction
    y: Fraction
    value: Fraction
    places: int = 0

def parse(s):
    s = re.sub(r"^(?:请)?(?:计算|求值):?", "", s).rstrip("?。")
    mul = s.replace("乘","*").removesuffix("=多少").removesuffix("=")
    m = re.fullmatch(r"(\d{1,3}\.\d{1,3})\*(\d{1,2})", mul, re.ASCII)
    reverse = re.fullmatch(r"(\d{1,2})\*(\d{1,3}\.\d{1,3})", mul, re.ASCII)
    if m or reverse:
        a,b = m.groups() if m else reverse.groups()[::-1]
        x,y = number(a),number(b)
        if x > 0 and y > 0:
            return Problem("decimal",x,y,x*y,len(a.split(".")[1]))
    m = re.fullmatch(r"([1-9][0-9]?/[1-9][0-9]?)\+([1-9][0-9]?/[1-9][0-9]?)", mul)
    if m:
        x,y = map(number,m.groups())
        if x < 1 and y < 1 and x.denominator != y.denominator:
            return Problem("fraction", x, y, x+y)
    m = re.fullmatch(r"([1-9][0-9]{0,2})的([1-9][0-9]?%)是多少",s)
    if m:
        x,y = map(number,m.groups())
        return Problem("percent",x,y,x*y)
    m = re.fullmatch(r"长方形的?长(?:为|是)?([1-9][0-9]?)厘米,宽(?:为|是)?([1-9][0-9]?)厘米[,。]?(?:求|它的)?面积(?:是)?多少平方厘米",s)
    if m:
        x,y = map(number,m.groups())
        return Problem("area", x,y,x*y)
    return None

def pair(a,b,x,y):
    return (a,b) in ((x,y),(y,x))

def method(p, raw):
    """Classify a complete method clause, rejecting unknown extra assertions."""
    text = raw.strip(",;。")
    if not text:
        return "none"
    if re.search(r"分母(?:也|都|直接)?(?:相)?加|分子分母(?:分别|都|直接)?(?:相)?加|加分母|分子相乘|往右|向右|右移|长加宽|长\+宽|用周长|算周长|我猜|蒙的|不确定|不会|不能用|算错",text):
        return "conflict"
    text = re.sub(r"^(?:我)?(?:是)?(?:先)?(?:用|计算|算)?","",text)
    if p.topic == "fraction":
        if text in ("通分","找公分母","先通分","通分了"):
            return "partial"
        if re.fullmatch(r"(?:把(?:两个)?分数)?(?:通分|通分后|化成同分母|把分母化成一样的)(?:以后|之后|后)?[,;]?(?:再|然后|接着)?(?:把|将)?(?:两个)?分子(?:相加|加起来|加在一起)(?:[,;]?分母不变)?",text):
            return "method"
        m = re.fullmatch(rf"(?:通分(?:成|后)?[,;]?)?({F})(?:\+|和|、)({F})(?:,?再(?:把)?分子(?:相加|加起来|加在一起))?",text)
        if m:
            a,b=m.groups()
            if not pair(number(a),number(b),p.x,p.y):
                return "conflict"
            if a.split("/")[1] == b.split("/")[1]:
                return "method"
            return "conflict" if "通分" in text or "分子" in text else "none"
        m = re.fullmatch(rf"({F})=({F})[,;]({F})=({F})",text)
        if m:
            a,b,c,d=m.groups()
            valid = pair(number(a),number(c),p.x,p.y) and number(a)==number(b) and number(c)==number(d)
            return "method" if valid and b.split("/")[1]==d.split("/")[1] else "conflict"
    if p.topic == "decimal":
        text = text.replace("乘","*")
        # Normalize just the leading spoken product without dropping any suffix.
        text = re.sub(rf"^(?:把它当成?)?({D}[*]{D}),?(?:算出了?|算得|得到)(?=[0-9])",
                      r"\1=", text)
        a,b = p.x * 10**p.places, p.y
        places = r"(?:再|然后)?(?:这里)?(?:应该)?(?:把)?(?:积|原式|原来|小数点)?(?:一共|有|应有|保留|点|点回|往左数|从右往左数|向左移|往左移|向左移动)?([123一二两三])位(?:小数)?"
        m = re.fullmatch(places,text)
        if m:
            return "places" if number(m[1]) == p.places else "conflict"
        m = re.fullmatch(rf"({D})\*({D})(?:(?:=|得|得到|是)({D}))?(?:[,;]?(.*))?",text)
        if m:
            u,v = number(m[1]),number(m[2])
            if m[3] and number(m[3]) != u*v:
                return "conflict"
            if not pair(u,v,a,b):
                return "none" if pair(u,v,p.x,p.y) and not m[4] else "conflict"
            if not m[4]:
                return "scaled" if m[3] else "none"
            tail = m[4].lstrip(",;")
            k = re.fullmatch(places,tail)
            divide = re.fullmatch(r"(?:再)?(?:除以|÷|缩小)(\d{1,4})倍?",tail)
            if k:
                return "method" if number(k[1])==p.places else "conflict"
            if divide:
                return "method" if int(divide[1])==10**p.places else "conflict"
            return "unknown"
        k = re.fullmatch(r"(?:按整数(?:算|\*|做\*法)|把小数当成整数\*)[,;]?"+places,text)
        if k:
            return "method" if number(k[1])==p.places else "conflict"
    if p.topic == "area":
        text = text.replace("乘","*")
        if text in ("长*宽","宽*长","面积=长*宽","面积=宽*长"):
            return "method"
        m = re.fullmatch(r"(?:面积=)?(\d{1,2})(厘米)?\*(\d{1,2})(厘米)?",text)
        if m:
            return "method" if m[2]==m[4] and pair(int(m[1]),int(m[3]),p.x,p.y) else "conflict"
    if p.topic == "percent":
        text = text.replace("乘","*")
        conversion = re.fullmatch(rf"({D}%)(?:是|=|就是|化成)({D}|{F})[,;](?:所以|再)?(.+)",text)
        if conversion:
            if not number(conversion[1]) == number(conversion[2]) == p.y:
                return "conflict"
            text = conversion[3]
        if text in ("总量*百分数","总数*百分数","把百分数化成小数再*总量"):
            return "method"
        m = re.fullmatch(rf"({D}%?|{F})\*({D}%?|{F})",text)
        if m:
            return "method" if pair(number(m[1]),number(m[2]),p.x,p.y) else "conflict"
    return "unknown"

def split_reply(p, text):
    # Separate final claims from intermediate calculations without searching for a matching number.
    prefix = r"(?:(?:所以|因此|最后|就)?(?:答案|结果|得数|面积|积)?(?:是|为|:|=)?)"
    token = rf"({VALUE})({UNITS})?"
    bare = re.fullmatch(prefix+token,text)
    if bare:
        return "",bare[1],bare[2] or ""
    lead = re.fullmatch(prefix+token+r"[,;。](.+)",text)
    if lead:
        return lead[3],lead[1],lead[2] or ""
    if p.topic == "fraction" and re.fullmatch(rf"{F}={F}[,;]{F}={F}",text):
        return text,None,""
    if p.topic == "decimal" and method(p,text) in ("method","scaled","places"):
        return text,None,""
    # An equation chain is admissible only after checking the original pair too.
    if p.topic=="fraction" and text.count("=")==2 and "+" in text.split("=")[0]:
        first, rest = text.split("=",1)
        if method(p,first) in ("method","none"):
            text = rest
    m = re.fullmatch(rf"(.+?)(?:[,;。]{prefix}|(?<=位)是|(?<=位小数)是|(?:因此|所以|结果|答案|得数|最后)(?:是|为|:|=)?|=){token}",text)
    if m:
        return m[1],m[2],m[3] or ""
    return text,None,""

def is_stop(text):
    return re.fullmatch(STOP,text) or re.fullmatch(PAUSE,text) or re.search(
        r"(?:今天先到这里|不想做了|先不算了|不算了|先停一下)$",text)


def decide(payload):
    if not isinstance(payload,dict) or set(payload)!={"problem","turns"}:
        return {"status":"invalid"}
    problem,turns = payload["problem"], payload["turns"]
    if (not isinstance(problem,str) or not 0<len(problem)<=120 or not isinstance(turns,list)
            or len(turns)>32 or any(not isinstance(t,str) or not 0<len(t)<=220 for t in turns)):
        return {"status":"invalid"}
    question=tidy(problem)
    if re.search(r"如图|看图|图中|图示|阴影|涂色部分|涂色区域|附图|下图|表中|如下表|□|方框",question):
        # A text description can fully specify a picture. Defer when a
        # relation is supplied instead of demanding that the image be sent.
        if re.search(r"等分|均分|平均分|分之|一半|对角线|占|涂了|全部",question):
            return {"status":"review"}
        return {"status":"clarify"}
    p=parse(question)
    if not p:
        return {"status":"unsupported"}
    def output(status):
        return {"status":status,"topic":p.topic}
    asked = verified = reasoned = scaled = places = blocked = False
    status="start"
    def finish(status, index):
        # A retraction or an added condition can invalidate earlier evidence.
        # Hand the whole context back to the tutor instead of replaying praise.
        if index + 1 < len(turns):
            if is_stop(tidy(turns[-1])):
                return output("stopped")
            return output("review")
        return output(status)

    for index, turn in enumerate(turns):
        text=tidy(turn)
        if not text:
            return {"status":"invalid"}
        if is_stop(text):
            return output("stopped")
        if re.fullmatch(HELP,text):
            status="hint"
            continue
        if re.fullmatch(DONE,text):
            if verified and asked and not blocked:
                return finish("result_only", index)
            if "不想" in text:
                return output("stopped")
            status="review"
            continue
        work,claim,unit=split_reply(p,text)
        kind=method(p,work)
        # Never allow a final number to validate an explicitly false equation
        # involving different operands, e.g. the scaled integer product.
        if p.topic=="decimal" and claim is not None:
            eq = re.fullmatch(
                rf"(?:我)?(?:是)?(?:先)?(?:用|计算|算|把它当成?)?({D})[*乘]({D})"
                rf",?(?:=|算出了?|算得|得到)({D})", text)
            if eq and number(eq[1])*number(eq[2])!=number(eq[3]):
                kind="conflict"
        adequate = kind=="method"
        if claim is not None:
            n=number(claim)
            if unit!=("平方厘米" if p.topic=="area" else ""):
                verified=False
                # Preserve a verified area setup when only the final unit is wrong.
                reasoned=adequate and n==p.value and p.topic=="area"
                blocked=kind in ("conflict","unknown")
                scaled=places=False
                status="check_unit"
                continue
            if n!=p.value:
                verified=False
                # Valid equivalent addends are evidence even if the sum needs correcting.
                reasoned=adequate and p.topic=="fraction"
                blocked=bool(work) and not reasoned
                scaled=places=False
                if p.topic=="decimal" and n==p.value*10**p.places and kind=="none":
                    scaled=True
                    status="intermediate"
                else:
                    status="retry"
                continue
            verified=True
        if kind in ("conflict","unknown"):
            blocked=True
            scaled=places=reasoned=False
            status="check_method" if kind=="conflict" else "review"
            continue
        if kind=="scaled":
            scaled=True
        if kind=="places":
            places=True
        if adequate or (scaled and places):
            reasoned=True
            blocked=False
        elif kind=="scaled" and not verified:
            status="intermediate"
            continue
        if verified and reasoned:
            return finish("complete", index)
        if verified:
            if blocked:
                status="check_method"
            elif not asked:
                asked=True
                status="confirm"
            elif claim is not None:
                return finish("result_only", index)
            else:
                status="review"
        elif reasoned:
            status="need_result"
        else:
            status="review"
    return output(status)

def verify(payload):
    try:
        return decide(payload)
    except (ValueError,ZeroDivisionError,OverflowError):
        return {"status":"invalid"}

def unique(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs):
        raise ValueError
    return obj

if __name__=="__main__":
    try:
        raw = sys.stdin.buffer.read(16385)
        if len(raw)>16384:
            raise ValueError
        result=verify(json.loads(raw.decode("utf-8"), object_pairs_hook=unique))
    except (ValueError,RecursionError):
        result={"status":"invalid"}
    print(json.dumps(result,ensure_ascii=False))
