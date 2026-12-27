# Precision limits the text before padding. A combining mark counts separately.
for text in ("", "abc", "naïve café", "Ship it 🚀 now", "日本語", "e\u0301"):
    for n in range(len(text.encode()) + 2):
        prefix = text[:n]
        assert f"{text:.{n}}" == prefix
        assert "{:.{}s}".format(text, n) == prefix
        assert ("%." + str(n) + "s") % text == prefix
        assert f"{text:日>10.{n}}" == prefix.rjust(10, "日")
        assert f"{text:🚀<10.{n}}" == prefix.ljust(10, "🚀")
        assert f"{text:010.{n}s}" == prefix.ljust(10, "0")
        assert "%10.*s" % (n, text) == prefix.rjust(10)
        assert text.zfill(n) == "0" * max(0, n - len(text)) + text

assert f"{'abc':05}" == "abc00"
assert f"{'abc':010.2}" == "ab00000000"
assert f"{'é':>05}" == "0000é"
assert f"{-42:05}" == "-0042"
assert format("é🚀x", "界^5.2s") == "界é🚀界界"
assert format(ord("🚀"), "3c") == "  🚀"
assert "-é".zfill(4) == "-00é"
assert "+日本".zfill(5) == "+00日本"
assert b"-\xc3\xa9".zfill(4) == b"-0\xc3\xa9"

spaces = (
    " \t\n\v\f\r\x1c\x1d\x1e\x1f\x85\xa0\u1680"
    + "".join(chr(i) for i in range(0x2000, 0x200B))
    + "\u2028\u2029\u202f\u205f\u3000"
)
for space in spaces:
    assert space.isspace()
    assert ("a" + space + "b").split() == ["a", "b"]
    text = space + "é" + space * 2 + "日" + space + "🚀" + space
    assert text.split() == text.rsplit() == ["é", "日", "🚀"]
    assert text.split(None, 0) == [text[1:]]
    assert text.rsplit(None, 0) == [text[:-1]]
    assert text.split(None, 1) == ["é", text[4:]]
    assert text.rsplit(None, 1) == [text[:5], "🚀"]

assert spaces.split() == spaces.rsplit() == []
assert "\ud800\u3000a".split() == ["\ud800", "a"]
assert "a\u200bb".split() == ["a\u200bb"]
assert "a\xa0b".split(" ") == ["a\xa0b"]
assert b"a\x1cb".split() == [b"a\x1cb"]
