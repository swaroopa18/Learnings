# https://leetcode.com/problems/encode-and-decode-strings/description/
# (LeetCode 271 - Premium; also on NeetCode / LintCode 659)
import json
from typing import List


class Codec:
    """
    Encode and Decode Strings Problem

    Problem: Design an algorithm to encode a list of strings into ONE string,
    send it over the network, and decode it back to the ORIGINAL list.

    Constraints / gotchas:
    - Strings can contain ANY character (including '#', ',', digits, unicode)
    - Strings can be empty:  [""]  must differ from  []
    - The encoder/decoder must be stateless (no shared globals / class vars)

    Let n = number of strings, L = total number of characters across all strings.
    """

    # APPROACH 0: NAIVE DELIMITER (WRONG - shown only as a pitfall)
    # Time: O(L), Space: O(L)
    def encode_naive(self, strs: List[str]) -> str:
        """
        Join with a special character, e.g. ','.join(strs) and split(',') back.

        WHY IT FAILS:
        - ["a,b", "c"]  -> "a,b,c" -> decodes to ["a","b","c"]  (WRONG)
        - Any delimiter we pick can also appear INSIDE a string.
        - [] and [""] both encode to "" -> ambiguous.

        TAKEAWAY: We need a way to know where a string ends that does NOT
        depend on what characters the string contains.
        """
        return ",".join(strs)

    # APPROACH 1: LENGTH PREFIX + DELIMITER  (YOUR SOLUTION)
    # Time: O(L), Space: O(L)   [O(L^2) worst case if you use str += in a loop]
    def encode(self, strs: List[str]) -> str:
        """
        Format:  <length>#<string><length>#<string>...
        Example: ["lint","code","love","you"] -> "4#lint4#code4#love3#you"

        KEY INSIGHTS:
        1. Length tells us EXACTLY how many chars to read, so the content of the
           string is never inspected -> '#' inside a string is harmless.
        2. The '#' only separates the length digits from the content. Since the
           length is digits only, the FIRST '#' after a number is always ours.
        3. Empty string -> "0#"  so [""] -> "0#" while [] -> ""  (unambiguous).

        Tip: build with a list + ''.join() instead of str += (strings are
        immutable in Python, += can copy each time).
        """
        parts = []
        for s in strs:
            parts.append(f"{len(s)}#{s}")
        return "".join(parts)

    def decode(self, s: str) -> List[str]:
        """
        Walk with pointer i:/
        - read digits until '#'  -> that's the length
        - take exactly `length` characters after '#'
        - move i past them and repeat
        """
        res = []
        i = 0
        while i < len(s):
            j = i
            while s[j] != "#":          # find the delimiter after the length
                j += 1
            length = int(s[i:j])        # digits before '#'
            res.append(s[j + 1 : j + 1 + length])
            i = j + 1 + length          # jump to next length header
        return res

    # APPROACH 2: LENGTH PREFIX + SLICING (SAME IDEA, CLEANER / FASTER)
    # Time: O(L), Space: O(L)
    def encode_slicing(self, strs: List[str]) -> str:
        """Same format as Approach 1: '<len>#<str>'."""
        return "".join(f"{len(s)}#{s}" for s in strs)

    def decode_slicing(self, s: str) -> List[str]:
        """
        Use str.find('#', i) (C-speed) instead of a manual char loop, and
        slice the content instead of appending char by char.

        Your version builds `st` one char at a time (st += s[i]) which can
        degrade to O(len^2) per string. Slicing is a single O(len) copy.
        """
        res = []
        i = 0
        while i < len(s):
            j = s.find("#", i)
            length = int(s[i:j])
            res.append(s[j + 1 : j + 1 + length])
            i = j + 1 + length
        return res

    # APPROACH 3: FIXED-WIDTH LENGTH HEADER (NO DELIMITER NEEDED)
    # Time: O(L), Space: O(L)
    HEADER = 4  # supports string lengths up to 9999

    def encode_fixed_header(self, strs: List[str]) -> str:
        """
        Format:  <4-digit length><string>...
        Example: ["hi","a"] -> "0002hi0001a"

        KEY INSIGHTS:
        1. No '#' at all - every header is exactly HEADER chars, so we know
           where the length ends without searching.
        2. Trade-off: max string length is limited by header width
           (10^HEADER - 1). Use a larger width, or 4 raw bytes (struct.pack)
           for real network protocols.
        3. Wastes space for short strings (always HEADER chars of overhead).
        """
        return "".join(str(len(s)).zfill(self.HEADER) + s for s in strs)

    def decode_fixed_header(self, s: str) -> List[str]:
        res = []
        i = 0
        while i < len(s):
            length = int(s[i : i + self.HEADER])
            i += self.HEADER
            res.append(s[i : i + length])
            i += length
        return res

    # APPROACH 4: ESCAPING (DELIMITER + ESCAPE CHARACTER)
    # Time: O(L), Space: O(L)
    def encode_escape(self, strs: List[str]) -> str:
        """
        Pick a delimiter and an escape rule so the delimiter can never be
        confused with real content:
          - Every '/' inside a string is written as '//'
          - Every string is terminated by '/:'

        Example: ["a/b", "", "c"] -> "a//b/:" + "/:" + "c/:"

        KEY INSIGHTS:
        1. '/:' can only appear as a real terminator, because any literal '/'
           in the data is doubled -> "//" followed by ':' reads as "/" + ":".
        2. Decoder reads left to right: "//" -> literal '/', "/:" -> end.
        3. Same idea as escaping quotes in CSV / JSON / shell strings.
        4. Content has to be scanned (unlike length-prefix), so a long string
           of '/' doubles in size.
        """
        return "".join(s.replace("/", "//") + "/:" for s in strs)

    def decode_escape(self, s: str) -> List[str]:
        res = []
        cur = []
        i = 0
        while i < len(s):
            if s[i] == "/":
                if s[i + 1] == "/":     # escaped slash -> literal '/'
                    cur.append("/")
                else:                   # "/:" -> end of current string
                    res.append("".join(cur))
                    cur = []
                i += 2
            else:
                cur.append(s[i])
                i += 1
        return res

    # APPROACH 5: JSON SERIALIZATION (PRACTICAL / "USE A LIBRARY")
    # Time: O(L), Space: O(L)
    def encode_json(self, strs: List[str]) -> str:
        """
        json.dumps handles all escaping for us.
        ["a,b", ""] -> '["a,b", ""]'

        KEY INSIGHTS:
        1. Best choice in real code - battle-tested, handles unicode, quotes,
           newlines, empty list vs [""] etc.
        2. Usually NOT accepted in interviews, since it hides the actual
           problem ("implement the protocol yourself").
        """
        return json.dumps(strs)

    def decode_json(self, s: str) -> List[str]:
        return json.loads(s)


# ---------------------------------------------------------------------------
# COMPARISON
# ---------------------------------------------------------------------------
# | Approach              | Time | Space | Needs scanning content? | Limits            |
# |-----------------------|------|-------|-------------------------|-------------------|
# | 0. Naive delimiter    | O(L) | O(L)  | yes                     | BROKEN            |
# | 1. Length + '#'       | O(L) | O(L)  | no  (jumps by length)   | none              |
# | 2. Length + slicing   | O(L) | O(L)  | no                      | none (faster)     |
# | 3. Fixed-width header | O(L) | O(L)  | no                      | max len per header|
# | 4. Escaping           | O(L) | O(L)  | yes (every char)        | up to 2x size     |
# | 5. JSON               | O(L) | O(L)  | yes (library)           | not interview-safe|
#
# BEST FOR INTERVIEWS: Approach 1/2 (length prefix). Easy to explain, handles
# every edge case, and decoding skips content instead of inspecting it.
#
# EDGE CASES TO TEST:
#   []              -> ""      -> []
#   [""]            -> "0#"    -> [""]
#   ["", ""]        -> "0#0#"  -> ["", ""]
#   ["#"]           -> "1##"   -> ["#"]
#   ["3#abc"]       -> "5#3#abc" -> ["3#abc"]   (content that looks like a header)
#   ["a/b", "//"]   (for the escape approach)
#   unicode: ["héllo", "日本語"]
# ---------------------------------------------------------------------------


if __name__ == "__main__":
    c = Codec()
    cases = [
        [],
        [""],
        ["", ""],
        ["#"],
        ["3#abc"],
        ["a,b", "c"],
        ["a/b", "//", ":"],
        ["lint", "code", "love", "you"],
        ["héllo", "日本語"],
    ]
    pairs = [
        ("length+#", c.encode, c.decode),
        ("slicing", c.encode_slicing, c.decode_slicing),
        ("fixed header", c.encode_fixed_header, c.decode_fixed_header),
        ("escape", c.encode_escape, c.decode_escape),
        ("json", c.encode_json, c.decode_json),
    ]
    for name, enc, dec in pairs:
        for case in cases:
            assert dec(enc(case)) == case, (name, case)
        print(f"{name:14s} OK")

    # Show why the naive approach is wrong
    assert c.encode_naive(["a,b", "c"]).split(",") != ["a,b", "c"]
    print("naive          broken (as expected)")