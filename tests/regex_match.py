import re

def match_ip(text: str):
    import re
    _OBJECT = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]\d|\d)"
    _IPV4 = re.compile(rf"(?<!\d)(?:{_OBJECT}\.){{3}}{_OBJECT}(?!\d)")
    result = _IPV4.finditer(text)
    return result

def is_valid_ipv4(text: str) -> bool:
    _IPV4_OBJECT = r"(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]\d|\d)"
    _IPV4 = re.compile(rf"(?<!\d)(?:{_IPV4_OBJECT}\.){{3}}{_IPV4_OBJECT}(?!\d)")
    if _IPV4.match(text):
        return True
    return False

if __name__=="__main__":
    _IPV6_OBJECT = r"(?:[A-F]|[0-9])+"
    _IPV6 = re.compile(rf"(?<!\d)(?:{_IPV6_OBJECT}\\:){{7}}{_IPV6_OBJECT}(?!\d)")
    print(re.match(_IPV6_OBJECT, "AB01"))
    print(_IPV6.match("AB01:"))