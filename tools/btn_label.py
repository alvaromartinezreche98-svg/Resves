"""v232 buttons: the label gets its own span (.btn__t) at build, so the hover arrow can hang off its end and the
label can make room for it by transform (no width change). Only buttons/links whose text comes first are wrapped;
buttons that start with an icon (WhatsApp, phone) keep their icon and get no arrow."""
import re

OPEN = re.compile(r'(<(a|button)\b[^>]*\bclass="(?:[^"]*\s)?(?:btn|link)(?:\s[^"]*)?"[^>]*>)(\s*)([^<]*\S[^<]*?)(\s*)(?=<svg|</\2>)')


def apply(html):
    return OPEN.sub(lambda m: m.group(1) + m.group(3) + '<span class="btn__t">' + m.group(4) + '</span>' + m.group(5), html)
