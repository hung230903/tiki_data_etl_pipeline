import re
from lxml.html import fromstring

# \s: tất cả các khoảng trắng (space, tab: \t, newline: \n, carriage return: \r)
# +: 1 hoặc nhiều lần liên tiếp
_whitespace_re = re.compile(r'\s+')
#
_keep_re = re.compile(r'[^\w\s\.,%+\-/:x]', re.UNICODE)


def clean_description(description):
    if not description:
        return ""

    try:
        text = fromstring(description).text_content()
    except:
        text = description

    text = _whitespace_re.sub(' ', text)

    text = _keep_re.sub('', text)

    text = re.sub(r'([.,%+\-/:])\1+', r'\1', text)

    return text.strip()
