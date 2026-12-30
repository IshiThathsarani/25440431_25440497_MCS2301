# MiniLang - MCS2301 Group Assignment

| Member | Index number |
|---|---|
| Ranagalage Sasanthi Lakmini | 25440431 |
| Ishini Thathsarani Perera Siriwardena | 25440497 |

Video (unlisted YouTube): 

## Our variant

`variant.txt` holds d1 = 1 and d2 = 7.

- `^` is **left-associative**, so `2 ^ 3 ^ 2` is 64.
- Construct A: **modulo** `e1 % e2`, on the same level as `*` and `/`.
- Construct B: built-in **`max(e1, e2)`**, written like a function call.

## Requirements

Python 3.10 or later. Only the standard library is used, so there is nothing to install or build.

## Files

| File | What it is |
|---|---|
| `minilang.py` | Command-line entry point |
| `minilang_kit/lexer.py` | Lexer from the starter kit (`max` added as a keyword) |
| `minilang_kit/parser.py` | Recursive-descent parser |
| `minilang_kit/ast_nodes.py` | AST node classes from the starter kit |
| `minilang_kit/typechecker.py` | Type checker |
| `minilang_kit/interpreter.py` | Interpreter, static and dynamic scoping |
| `minilang_kit/errors.py` | The three error types |
| `grammar.ebnf` | Grammar (Task 1) |
| `parse_tree.txt` | Parse trees for our three test sentences, one per line |
| `variant.txt` | d1 and d2 |
| `tests/public/` | The five public tests |
| `tests/own/` | Our 18 test programs |
| `run_tests.py` | Test runner from the starter kit |
| `results.txt` | Output of `python run_tests.py` |

## Running one program

    python minilang.py ast   tests/own/06_pow_left_assoc.ml
    python minilang.py check tests/own/06_pow_left_assoc.ml
    python minilang.py run   tests/own/06_pow_left_assoc.ml --scope=static
    python minilang.py run   tests/own/06_pow_left_assoc.ml --scope=dynamic

## Running all the tests

    python run_tests.py --cmd "python minilang.py"    # every test, and rewrites results.txt
    python run_tests.py tests/public --out public.txt # the public tests only
    python run_tests.py tests/own --out own.txt       # our tests only

`--cmd` only makes the commands in `results.txt` read `python minilang.py ...` and not the full path of the interpreter. Plain `python run_tests.py` gives the same results.

Each test file has its expected output in `# expect` comments at the top. The runner prints PASS or FAIL for each one. At the final tag all 72 expectations pass.

## Our tests

| File | What it tests | Commands that apply |
|---|---|---|
| `06_pow_left_assoc.ml` | Test sentence 1, left-associative `^` | ast, check, static, dynamic |
| `07_modulo.ml` | Test sentence for `%` | ast, check, static, dynamic |
| `08_max.ml` | Test sentence for `max` | ast, check, static, dynamic |
| `09_trunc_div_mod.ml` | `/` rounds toward zero, sign of `%` | ast, check, static, dynamic |
| `10_scope_limit.ml` | Scoping program 1 (static 32, dynamic 30) | ast, check, static, dynamic |
| `11_scope_param.ml` | Scoping program 2 (static 210, dynamic 20) | ast, check, static, dynamic |
| `12_bool_logic.ml` | `or`, `and`, `not` with a boolean result | ast, check, static, dynamic |
| `13_div_zero.ml` | Run-time error, division by zero | ast, check, static, dynamic |
| `14_neg_exponent.ml` | Run-time error, negative exponent | ast, check, static, dynamic |
| `15_mod_zero.ml` | Run-time error, modulo by zero | ast, check, static, dynamic |
| `16_dynamic_type_clash.ml` | Checks OK, but fails under dynamic scoping | ast, check, static, dynamic |
| `17_dynamic_recursion.ml` | Dynamic scoping makes a function recursive | ast, check, static, dynamic |
| `18_type_bool_arg.ml` | Type error, bool passed to a function | ast, check |
| `19_type_undeclared.ml` | Type error, undeclared variable | ast, check |
| `20_type_variant_ops.ml` | Type error inside `%` and `max` | ast, check |
| `21_parse_chained_cmp.ml` | Parse error, `1 < 2 < 3` | ast |
| `22_parse_max_comma.ml` | Parse error, missing comma in `max` | ast |
| `23_parse_missing_operand.ml` | Parse error, missing operand after `%` | ast |

To run every command for one of these by hand, use the four commands above with that file name. For the type-error and parse-error files only the commands in the last column are needed.

## Things to know

- `max` is a keyword, so it cannot be used as a variable or function name.
- There is no unary minus in our variant. Write `0 - 7` for a negative number.
- `and` and `or` are short-circuit.
- `let`, `let fun` and `if` need brackets when they are used as an operand, for example `1 + (if a then 2 else 3)`.
