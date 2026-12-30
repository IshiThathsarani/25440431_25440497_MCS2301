# Type error: a function takes an int, but the argument is a bool.
# expect ast: (fun inc n (+ n 1) (call inc (< 1 2)))
# expect check: TYPE ERROR: argument of 'inc' must be int, found bool
let fun inc(n) = n + 1 in inc(1 < 2)
