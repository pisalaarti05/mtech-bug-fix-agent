"""Authored development-independent cases. Each check is (positional arguments, expected).
A single [[original|reference]] region marks the intended change. No marker means clean.
"""

from textwrap import indent
import re

CASES = []


def case(signature, task, body, *checks):
    source = "def " + signature + ":\n" + indent(body, "    ") + "\n"
    match = re.search(r"\[\[(.*?)\|(.*?)\]\]", source, re.S)
    line = source.count("\n", 0, match.start()) + 1 if match else None

    def version(index):
        return (
            source[: match.start()] + match[index] + source[match.end() :]
            if match
            else source
        )

    CASES.append(
        dict(
            family=family,
            task=task,
            source=version(1),
            reference=version(2) if match else None,
            line=line,
            checks=checks,
        )
    )


family = "undefined_name"
case(
    "badge(first, last)",
    "Return the first initial, a period and the surname. Use just the surname if first is empty.",
    "if not first: return last\nreturn first[0] + '.' + [[lastname|last]]",
    (("Ana", "Roy"), "A.Roy"),
    (("", "Lee"), "Lee"),
    (("J", "Wu"), "J.Wu"),
)
case(
    "shipping(kg, rate)",
    "Charge rate per positive kilogram. Nonpositive weights cost zero.",
    "if kg <= 0: return 0\nreturn [[weight|kg]] * rate",
    ((3, 7), 21),
    ((0, 4), 0),
    ((8, 0), 0),
)
case(
    "last_event(events)",
    "Return the final event or None for no events.",
    "return [[event|events]][-1] if events else None",
    ((["x", "y"],), "y"),
    (([],), None),
    (([0],), 0),
)
case(
    "initials(names)",
    "Concatenate first letters of nonempty names, preserving case.",
    "return ''.join([[name|part]][0] for part in names if part)",
    ((["Sam", "", "das"],), "Sd"),
    (([""],), ""),
    ((["Bo"],), "B"),
)
case(
    "restock(stock, minimum)",
    "Return positive units needed to reach minimum or zero.",
    "gap = minimum - stock\nreturn [[deficit|gap]] if gap > 0 else 0",
    ((1, 9), 8),
    ((5, 4), 0),
    ((4, 4), 0),
)
case(
    "slug(label)",
    "Trim a label, lowercase it and replace spaces with hyphens. Blank input returns an empty string.",
    "clean = label.strip()\nif not clean: return ''\nreturn [[cleaned|clean]].lower().replace(' ', '-')",
    ((" Red Box ",), "red-box"),
    ((" ",), ""),
    (("ID",), "id"),
)
case(
    "read_port(config)",
    "Convert the port entry to an integer. Use 80 when absent.",
    "if 'port' not in config: return 80\nreturn int([[settings|config]]['port'])",
    (({"port": "443"},), 443),
    (({},), 80),
    (({"port": 0},), 0),
)
case(
    "rows_for(items, width)",
    "Count rows needed for a nonnegative item count and positive row width, including a partial row.",
    "full, extra = divmod(items, width)\nreturn full + 1 if [[remainder|extra]] else full",
    ((8, 3), 3),
    ((6, 3), 2),
    ((0, 2), 0),
)
case(
    "above_limit(values, limit)",
    "Keep values strictly above limit in original order.",
    "return [v for v in values if v > [[threshold|limit]]]",
    (([1, 4, 3], 3), [4]),
    (([], 5), []),
    (([-1, 0], -2), [-1, 0]),
)
case(
    "scale(points, factor)",
    "Scale each coordinate in a list by factor.",
    "scaled = []\nfor x in points:\n    scaled.append(x * [[multiplier|factor]])\nreturn scaled",
    (([3, -2], 4), [12, -8]),
    (([], 1), []),
    (([9], 0), [0]),
)
case(
    "suffix(path)",
    "Return the part after the final period or an empty string if absent.",
    "head, sep, tail = path.rpartition('.')\nreturn tail if sep else ''",
    (("a.b.png",), "png"),
    (("note",), ""),
    (("a.",), ""),
)
case(
    "aliases(users)",
    "Return the names of active records with boolean active and string name fields.",
    "return [u['name'] for u in users if u['active']]",
    (([{"name": "A", "active": True}],), ["A"]),
    (([],), []),
    (([{"name": "B", "active": False}],), []),
)
case(
    "zero_pad(code, width)",
    "Left pad a string of digits with zeroes to at least width.",
    "padding = max(0, width - len(code))\nreturn '0' * padding + code",
    (("7", 3), "007"),
    (("123", 1), "123"),
    (("", 2), "00"),
)
case(
    "first_match(values, key)",
    "Return the first index equal to key, or -1.",
    "for pos, value in enumerate(values):\n    if value == key: return pos\nreturn -1",
    (([2, 2], 2), 0),
    (([], 0), -1),
    (([1, 3], 3), 1),
)

family = "mutable_default"


def state(sig, task, kind, body, *checks):
    name, initial = kind
    # Move initialization into the function for omitted arguments.
    case(sig + "=" + initial + ")", task, body, *checks)
    item = CASES[-1]
    item["line"] = 1
    item["reference"] = item["source"].replace(
        "=" + initial + "):\n",
        "=None):\n    if " + name + " is None: " + name + " = " + initial + "\n",
        1,
    )


state(
    "visit(page, hits",
    "Increment and return the page count. Omitted counts start fresh per call.",
    ("hits", "{}"),
    "hits[page] = hits.get(page, 0) + 1\nreturn hits[page]",
    (("a",), 1),
    (("a",), 1),
    (("a", {"a": 4}), 5),
)
state(
    "breadcrumb(section, trail",
    "Append section to a path list and join with /. Omitted paths start empty each call.",
    ("trail", "[]"),
    "trail.append(section)\nreturn '/'.join(trail)",
    (("home",), "home"),
    (("faq",), "faq"),
    (("a", ["b"]), "b/a"),
)
state(
    "enqueue(job, queue",
    "Add a job at the front and return queue length. Each omitted queue is empty.",
    ("queue", "[]"),
    "queue.insert(0, job)\nreturn len(queue)",
    (("x",), 1),
    (("y",), 1),
    (("z", [1, 2]), 3),
)
state(
    "register(user, roles",
    "Set the user role to reader and return sorted usernames. Start fresh if no map is supplied.",
    ("roles", "{}"),
    "roles[user] = 'reader'\nreturn sorted(roles)",
    (("alex",), ["alex"]),
    (("kim",), ["kim"]),
    (("b", {"a": "admin"}), ["a", "b"]),
)
state(
    "range_span(value, samples",
    "Include value and return the numeric range. Without samples use only this value.",
    ("samples", "[]"),
    "samples.append(value)\nreturn max(samples) - min(samples)",
    ((4,), 0),
    ((-3,), 0),
    ((5, [1, 9]), 8),
)
state(
    "combine(options, base",
    "Merge options over base and return a shallow copy. Omitted base starts empty per call.",
    ("base", "{}"),
    "base.update(options)\nreturn base.copy()",
    (({"x": 1},), {"x": 1}),
    (({},), {}),
    (({"x": 2}, {"x": 0, "y": 3}), {"x": 2, "y": 3}),
)
state(
    "distinct(word, seen",
    "Return whether word is new, then record it. Omitted history starts fresh.",
    ("seen", "[]"),
    "fresh = word not in seen\nseen.append(word)\nreturn fresh",
    (("oak",), True),
    (("oak",), True),
    (("oak", ["oak"]), False),
)
state(
    "extend_bytes(chunk, buffer",
    "Extend a list of byte values with chunk and return the first two. Start fresh if omitted.",
    ("buffer", "[]"),
    "buffer.extend(chunk)\nreturn buffer[:2]",
    (([1, 2, 3],), [1, 2]),
    (([4],), [4]),
    (([6, 7], [5]), [5, 6]),
)
state(
    "memo(key, value, cache",
    "Keep the earliest value for a key in a given cache. No cache means a fresh call.",
    ("cache", "{}"),
    "return cache.setdefault(key, value)",
    (("id", 3), 3),
    (("id", 7), 7),
    (("x", 0, {"x": 9}), 9),
)
state(
    "balance(delta, account",
    "Apply delta to the balance field and return it. Omitted account starts at zero every call.",
    ("account", "{}"),
    "account['balance'] = account.get('balance', 0) + delta\nreturn account['balance']",
    ((10,), 10),
    ((-2,), -2),
    ((4, {"balance": 7}), 11),
)
case(
    "with_label(label, labels=None)",
    "Return a new list with label first, using an empty list when omitted.",
    "return [label] + list(labels or [])",
    (("x",), ["x"]),
    (("y",), ["y"]),
    (("b", ["a"]), ["b", "a"]),
)
case(
    "record_id(key, ids=())",
    "Return previous IDs followed by key as a list, starting empty by default.",
    "return [*ids, key]",
    ((4,), [4]),
    ((5,), [5]),
    ((3, [1, 2]), [1, 2, 3]),
)
case(
    "caption(text, prefix='')",
    "Concatenate prefix and text. Default to no prefix.",
    "prefix += text\nreturn prefix",
    (("x",), "x"),
    (("y",), "y"),
    (("a", "!"), "!a"),
)
case(
    "tally(items, counts=None)",
    "Return counts including supplied initial counts. Each omitted map is empty.",
    "if counts is None: counts = {}\nfor item in items:\n    counts[item] = counts.get(item,0) + 1\nreturn counts",
    ((["a"],), {"a": 1}),
    (([],), {}),
    ((["b"], {"b": 1}), {"b": 2}),
)

family = "duplicate_key"
case(
    "bounds(left, right)",
    "Return a map with min and max for the two numbers.",
    "low, high = sorted([left, right])\nreturn {'min':low, '[[min|max]]':high}",
    ((8, 2), {"min": 2, "max": 8}),
    ((0, 0), {"min": 0, "max": 0}),
    ((-3, 4), {"min": -3, "max": 4}),
)
case(
    "weekday(index)",
    "Map 0, 1 and 2 to Mon, Tue and Wed. Other integers return unknown.",
    "days = {0:'Mon', 1:'Tue', [[1|2]]:'Wed'}\nreturn days.get(index,'unknown')",
    ((1,), "Tue"),
    ((2,), "Wed"),
    ((5,), "unknown"),
)
case(
    "translate(token)",
    "Translate + to plus, - to minus and * to times. Leave other tokens unchanged.",
    "table = {'+':'plus','-':'minus','[[-|*]]':'times'}\nreturn table.get(token,token)",
    (("*",), "times"),
    (("-",), "minus"),
    (("?",), "?"),
)
case(
    "axis(point)",
    "Look up unit direction pairs (1,0) as east and (0,1) as north. Otherwise return None.",
    "names = {(1,0):'east', [[(1,0)|(0,1)]]:'north'}\nreturn names.get(tuple(point))",
    (([0, 1],), "north"),
    (([1, 0],), "east"),
    (([-1, 0],), None),
)
case(
    "receipt(net, tax)",
    "Return net, tax and gross fields where gross includes tax.",
    "return {'net':net, 'tax':tax, '[[net|gross]]':net + tax}",
    ((10, 2), {"net": 10, "tax": 2, "gross": 12}),
    ((0, 0), {"net": 0, "tax": 0, "gross": 0}),
    ((4, 0), {"net": 4, "tax": 0, "gross": 4}),
)
case(
    "flag_name(enabled)",
    "Return enabled for true, disabled for false and None for None.",
    "states = {True:'enabled', [[True|False]]:'disabled'}\nreturn states.get(enabled)",
    ((True,), "enabled"),
    ((False,), "disabled"),
    ((None,), None),
)
case(
    "split_name(full)",
    "Split once at the first space into given and family fields. Missing surname is empty.",
    "first, _, rest = full.partition(' ')\nreturn {'given':first,'[[given|family]]':rest}",
    (("Ada Lovelace",), {"given": "Ada", "family": "Lovelace"}),
    (("Jay",), {"given": "Jay", "family": ""}),
    (("M de V",), {"given": "M", "family": "de V"}),
)
case(
    "status(code)",
    "Map 200 to OK, 404 to missing and 500 to error. Other codes return other.",
    "codes = {200:'OK',\n         404:'missing',\n         [[404|500]]:'error'}\nreturn codes.get(code,'other')",
    ((404,), "missing"),
    ((500,), "error"),
    ((200,), "OK"),
)
case(
    "dimensions(w, h)",
    "Return a nested size map with w and h fields.",
    "return {'size': {'w':w, '[[w|h]]':h}}",
    ((2, 5), {"size": {"w": 2, "h": 5}}),
    ((1, 1), {"size": {"w": 1, "h": 1}}),
    ((0, 4), {"size": {"w": 0, "h": 4}}),
)
case(
    "currency(symbol)",
    "Map USD to dollars, EUR to euros, INR to rupees and anything else to None.",
    "labels = {'USD':'dollars','EUR':'euros','[[USD|INR]]':'rupees'}\nreturn labels.get(symbol)",
    (("INR",), "rupees"),
    (("USD",), "dollars"),
    (("X",), None),
)
case(
    "channels(k)",
    "Treat string 1 as text, integer 1 as number, otherwise unknown.",
    "return {'1':'text',1:'number'}.get(k,'unknown')",
    (("1",), "text"),
    ((1,), "number"),
    ((2,), "unknown"),
)
case(
    "palette(key)",
    "Return warm for red or gold and cool for blue. Otherwise None.",
    "return {'red':'warm','gold':'warm','blue':'cool'}.get(key)",
    (("gold",), "warm"),
    (("blue",), "cool"),
    (("gray",), None),
)
case(
    "pair(a,b)",
    "Return two records with an id field, in order.",
    "return [{'id':a},{'id':b}]",
    ((3, 4), [{"id": 3}, {"id": 4}]),
    ((0, 0), [{"id": 0}, {"id": 0}]),
    (("a", "b"), [{"id": "a"}, {"id": "b"}]),
)
case(
    "case_tag(key)",
    "Return 1 for A and 2 for a, otherwise 0.",
    "return {'A':1,'a':2}.get(key,0)",
    (("A",), 1),
    (("a",), 2),
    (("b",), 0),
)

family = "boundary"
case(
    "valid_index(index, size)",
    "Check if index is a valid nonnegative zero-based position in a sequence of given size.",
    "return 0 <= index [[<=|<]] size",
    ((3, 3), False),
    ((2, 3), True),
    ((-1, 3), False),
    ((0, 0), False),
)
case(
    "page_numbers(count)",
    "List all one-based page numbers for a nonnegative page count.",
    "return list(range(1, [[count|count + 1]]))",
    ((3,), [1, 2, 3]),
    ((0,), []),
    ((1,), [1]),
)
case(
    "free_space(used, capacity)",
    "Allow a write of one unit if it will fit. Inputs are nonnegative integers.",
    "return used + 1 [[<|<=]] capacity",
    ((9, 10), True),
    ((10, 10), False),
    ((0, 10), True),
)
case(
    "trim_edges(text)",
    "Remove exactly the first and last characters, returning empty for short strings.",
    "return text[1:[[-2|-1]]]",
    (("abcd",), "bc"),
    (("ab",), ""),
    (("",), ""),
)
case(
    "active(day, start, end)",
    "Subscription includes both the start and end dates, given as integer days.",
    "return start [[<|<=]] day <= end",
    ((4, 4, 9), True),
    ((9, 4, 9), True),
    ((3, 4, 9), False),
    ((10, 4, 9), False),
)
case(
    "chunks_needed(n, block)",
    "Count blocks required for n nonnegative units, with positive integer block size.",
    "return (n + [[block|block - 1]]) // block",
    ((8, 4), 2),
    ((9, 4), 3),
    ((0, 4), 0),
)
case(
    "last_n(values, n)",
    "Return the final n entries, with an empty list for zero. n is nonnegative.",
    "if n [[<|<=]] 0: return []\nreturn values[-n:]",
    (([1, 2], 0), []),
    (([1, 2], 1), [2]),
    (([1], 4), [1]),
)
case(
    "days_left(today, deadline)",
    "Count days from today through deadline, inclusive. Return zero after the deadline.",
    "return max(0, deadline - [[today|today + 1]])",
    ((5, 5), 1),
    ((6, 5), 0),
    ((1, 4), 4),
)
case(
    "midpoint(items)",
    "Return the left middle value for even lengths and the middle for odd lengths. Input is nonempty.",
    "index = [[len(items)|(len(items) - 1)]] // 2\nreturn items[index]",
    (([1, 2, 3, 4],), 2),
    (([3],), 3),
    (([4, 6, 9],), 6),
)
case(
    "fits(text)",
    "A string length of 8 through 16 inclusive is acceptable.",
    "length = len(text)\nreturn 8 <= length [[<|<=]] 16",
    (("x" * 16,), True),
    (("x" * 8,), True),
    (("x" * 17,), False),
    (("x" * 7,), False),
)
case(
    "window(x, a, b)",
    "Check membership in a half-open interval including a and excluding b.",
    "return a <= x < b",
    ((1, 1, 3), True),
    ((3, 1, 3), False),
    ((1, 1, 1), False),
)
case(
    "odd_slots(n)",
    "List positive odd integers strictly below n.",
    "return list(range(1,n,2))",
    ((5,), [1, 3]),
    ((6,), [1, 3, 5]),
    ((1,), []),
)
case(
    "prefix(values,n)",
    "Return up to n items from the start. n is nonnegative.",
    "return values[:n]",
    (([1, 2], 0), []),
    (([1, 2], 3), [1, 2]),
    (([4, 5], 1), [4]),
)
case(
    "overnight(hour)",
    "For integer hours 0 to 23, night starts at 22 and ends just before 6.",
    "return hour >= 22 or hour < 6",
    ((22,), True),
    ((5,), True),
    ((6,), False),
    ((21,), False),
)

family = "aggregation"
case(
    "mean_score(scores)",
    "Return the arithmetic mean of a nonempty numeric list.",
    "return sum(scores) / [[len(set(scores))|len(scores)]]",
    (([2, 2, 8],), 4.0),
    (([0, 4],), 2.0),
    (([9],), 9.0),
)
case(
    "positive_count(values)",
    "Count strictly positive entries including repeated values.",
    "return sum([[x|1]] for x in values if x > 0)",
    (([3, 3, -1],), 2),
    (([],), 0),
    (([0, 1],), 1),
)
case(
    "weighted_cost(lines)",
    "Each line is a unit price and quantity pair. Sum line costs.",
    "return sum(price [[+|*]] qty for price, qty in lines)",
    (([[3, 4], [5, 2]],), 22),
    (([],), 0),
    (([[8, 0]],), 0),
)
case(
    "net_flow(changes)",
    "Return the signed net change including withdrawals represented by negatives.",
    "return sum([[abs(v)|v]] for v in changes)",
    (([10, -4],), 6),
    (([3, 4],), 7),
    (([],), 0),
)
case(
    "product(factors)",
    "Multiply the factors. The empty product is one.",
    "out = [[0|1]]\nfor x in factors:\n    out *= x\nreturn out",
    (([2, 3, -2],), -12),
    (([0, 3],), 0),
    (([],), 1),
)
case(
    "unique_buyers(ids)",
    "Count distinct buyer IDs, ignoring repeated purchases.",
    "return len([[ids|set(ids)]])",
    (([2, 2, 3],), 2),
    (([],), 0),
    (([4, 7],), 2),
)
case(
    "coldest(temperatures)",
    "Return the lowest reading from a nonempty series.",
    "return [[max|min]](temperatures)",
    (([8, -2, 5],), -2),
    (([6],), 6),
    (([-4, -3],), -4),
)
case(
    "paid_total(records)",
    "Sum the amounts of paid records only. Every record has amount and paid fields.",
    "return sum(r['amount'] for r in records if [[not r['paid']|(r['paid'])]])",
    (([{"paid": True, "amount": 3}, {"paid": False, "amount": 8}],), 3),
    (([],), 0),
    (([{"paid": False, "amount": 4}],), 0),
)
case(
    "column_totals(rows)",
    "Sum each column of a rectangular numeric matrix. An empty matrix returns an empty list.",
    "return [sum(group) for group in [[rows|zip(*rows)]]]",
    (([[1, 2], [3, 4]],), [4, 6]),
    (([],), []),
    (([[3, 5, 1]],), [3, 5, 1]),
)
case(
    "price_range(prices)",
    "Return highest minus lowest for a nonempty list of prices.",
    "return max(prices) [[+|-]] min(prices)",
    (([4, 9, 2],), 7),
    (([5],), 0),
    (([0, 7],), 7),
)
case(
    "sum_distinct(values)",
    "Add each distinct integer only once.",
    "return sum(set(values))",
    (([2, 2, 5],), 7),
    (([],), 0),
    (([-1, 1, 1],), 0),
)
case(
    "longest(words)",
    "Return the greatest word length or zero for an empty list.",
    "return max((len(w) for w in words), default=0)",
    ((["z", "aaa"],), 3),
    (([],), 0),
    (([""],), 0),
)
case(
    "gross_volume(changes)",
    "Sum magnitudes of changes irrespective of direction.",
    "return sum(abs(x) for x in changes)",
    (([-4, 2],), 6),
    (([],), 0),
    (([0, 5],), 5),
)
case(
    "row_totals(rows)",
    "Return one sum for each row, including empty rows.",
    "return [sum(row) for row in rows]",
    (([[1, 2], [4, 5]],), [3, 9]),
    (([[]],), [0]),
    (([],), []),
)
