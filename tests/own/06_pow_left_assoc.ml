# Test sentence 1. '^' is left-associative in our variant (d1 = 1 is odd).
# (2 ^ 3) ^ 2 = 64, then 64 - 4 - 1 = 59. Right-associative would give 507.
# expect ast: (- (- (^ (^ 2 3) 2) 4) (* 1 1))
# expect check: OK
# expect static: 59
# expect dynamic: 59
2 ^ 3 ^ 2 - 4 - 1 * 1
