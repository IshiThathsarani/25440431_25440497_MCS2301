# Division rounds toward zero and '%' takes the sign of the left operand.
# (0 - 7) / 2 = -3 and (0 - 7) % 2 = -1, so -3 * 10 + -1 = -31
# expect ast: (+ (* (/ (- 0 7) 2) 10) (% (- 0 7) 2))
# expect check: OK
# expect static: -31
# expect dynamic: -31
(0 - 7) / 2 * 10 + (0 - 7) % 2
