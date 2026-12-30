# Run-time error for construct A: modulo by zero.
# expect ast: (% (max 8 3) (- 4 4))
# expect check: OK
# expect static: RUNTIME ERROR: modulo by zero
# expect dynamic: RUNTIME ERROR: modulo by zero
max(8, 3) % (4 - 4)
