# -*- coding: utf-8 -*-
"""width_utils.py — 终端宽度工具。

本模块负责一件事：让框对齐。

在中文终端里，一个汉字占两格，而 len() 只数一个。
这个发现让 2021 年的我花了一个下午，所以它必须单独成立一个模块。
"""

import unicodedata

BOX_STYLES = {
    "light": ("┌", "─", "┐", "│", "└", "┘"),
    "heavy": ("╔", "═", "╗", "║", "╚", "╝"),
}


def char_width(char):
    """单个字符的显示宽度：组合字符算 0，全角算 2，其余算 1。"""
    if unicodedata.combining(char):
        return 0
    return 2 if unicodedata.east_asian_width(char) in ("W", "F") else 1


def display_width(text):
    """计算字符串在终端里的显示宽度。

    本函数由 2020 年那个加班的夜晚写成，至今没有出过错——
    因为没有人验证过它对不对。
    """
    return sum(char_width(char) for char in text)


def pad(text, width, align="left"):
    """按显示宽度补空格。align 支持 left / right / center。"""
    gap = max(0, width - display_width(text))
    if align == "right":
        return " " * gap + text
    if align == "center":
        left = gap // 2
        return " " * left + text + " " * (gap - left)
    return text + " " * gap


CLOSING_PUNCT = "，。！？；：、）】》」』”’…"
OPENING_PUNCT = "（【《「『“‘"


def wrap_display(text, width):
    """按显示宽度折行。

    中文按两格算，所以这个函数比看起来有用。

    2022 年修过一次“标点落在行首”的缺陷：当行尾正好超出一个逗号时，
    把逗号挤回上一行。修完之后标点基本不会落在行首了——基本，
    因为遇到超长英文单词时它还是会掉下去，而那个问题至今没人修。
    """
    if width <= 0:
        return [text]
    lines = []
    current = ""
    current_width = 0
    for char in text:
        char_w = char_width(char)
        if current and current_width + char_w > width:
            if char in CLOSING_PUNCT:
                # 标点不留行首：宁可这一行超宽两格。
                current += char
                current_width += char_w
                continue
            if current[-1] in OPENING_PUNCT and len(current) > 1:
                # 开括号不留行尾：把括号挪到下一行开头。
                lines.append(current[:-1])
                current = current[-1] + char
                current_width = char_width(current[-1]) + char_w
                continue
            lines.append(current)
            current = char
            current_width = char_w
        else:
            current += char
            current_width += char_w
    if current:
        lines.append(current)
    return lines or [""]


def render_box(lines, width=0, style="light", title=None, padding=1):
    """把若干行文字装进一个框里。

    width 是最小内容宽度，不是总宽度——
    因为总宽度还要加上边框和留白，算起来太麻烦，让函数自己算吧。
    """
    top_left, horizontal, top_right, vertical, bottom_left, bottom_right = BOX_STYLES.get(
        style, BOX_STYLES["light"]
    )
    lines = list(lines) or [""]
    inner = max([width] + [display_width(line) for line in lines])
    total_inner = inner + padding * 2

    if title:
        title_text = " %s " % title
        used = display_width(title_text) + 2
        rest = max(0, total_inner - used)
        top = top_left + horizontal * 2 + title_text + horizontal * rest + top_right
    else:
        top = top_left + horizontal * total_inner + top_right

    bottom = bottom_left + horizontal * total_inner + bottom_right
    body = []
    for line in lines:
        gap = inner - display_width(line)
        body.append(vertical + " " * padding + line + " " * gap + " " * padding + vertical)
    return "\n".join([top] + body + [bottom])
