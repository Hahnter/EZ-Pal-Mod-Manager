"""Small wording helpers shared by the app and the command line."""

from pallang import tr, trn


def plural(n, one, many=None):
    """'1 mod', '3 mods', '1 change', '2 changes' -- never 'mod(s)'.

    The whole phrase is translated, so a language file sees "{n} mod" with
    its plural form. Pass literal words: tools/make_template.py reads them.
    """
    return trn(f"{{n}} {one}", f"{{n}} {many or one + 's'}", n)


def and_list(words):
    """'A', 'A and B', 'A, B and C'."""
    words = list(words)
    if len(words) < 2:
        return "".join(words)
    return tr("{items} and {last}", items=tr(", ").join(words[:-1]), last=words[-1])
