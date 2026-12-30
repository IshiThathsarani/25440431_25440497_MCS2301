# Type error in our own constructs: '%' is given a bool operand inside max.
# expect ast: (let ok (< 2 3) (max (% 10 ok) 4))
# expect check: TYPE ERROR: '%' needs int operands, found int and bool
let ok = 2 < 3 in max(10 % ok, 4)
