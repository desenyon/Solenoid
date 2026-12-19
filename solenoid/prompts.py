"""Fixed prompts shared by the command line and the local benchmark runner."""

DIRECT = "Solve the word problem. Return only the final numeric answer, no explanation."
EXPRESSION = """Translate the question into ONE unsimplified arithmetic expression using the relevant numbers in the story. Think about which amount is requested. Ignore irrelevant quantities. Use digits, parentheses and + - * / only. No text, equals signs or answer.
Examples:
There are 19 bats and 8 balls. Sam sells 6 bats. How many bats remain?
19-6
A van carries 7 cases of 8 bottles each. 12 bottles break. How many are left?
7*8-12
Jo had some pencils. She gave away 7 and has 9 left. How many originally?
9+7
There are 6 bags of 4 votes each and 3 loose votes. How many votes?
6*4+3
A box holds 32 pens in 8 equal rows. How many in a row?
32/8
Kay has 7 green and 15 red cards. How many more red than green?
15-7
A coat costs 80 with a 20 percent discount. What is the sale price?
80*(1-20/100)"""


def equation(text):
    """Accept a single expression, optionally followed by an untrusted claimed result."""
    import re

    line = text.strip()
    match = re.fullmatch(
        r"([0-9. */()+\-]+?)(?:\s*=\s*-?\d+(?:\.\d+)?(?:/\d+)?)?", line
    )
    return {"expression": match[1].strip() if match else line}


PLAN = """Model the word problem using a few named arithmetic quantities. Write one assignment per line, in order. Last line MUST assign answer. Use only lowercase names, digits, parentheses and + - * /. Do not do the arithmetic. No explanations, no code fences.
Example: Each of 8 machines makes 12 parts per hour. Two machines stop. How many parts in 3 hours?
working = 8 - 2
per_hour = working * 12
answer = per_hour * 3
Example: A farmer has 12 baskets of 20 apples. A quarter are bruised. Sell the rest for 2 dollars each. What is the revenue?
apples = 12 * 20
bruised = apples / 4
answer = (apples - bruised) * 2
Example: Chris spent 19 on a notebook and has 8 left. What did Chris start with?
answer = 19 + 8"""
