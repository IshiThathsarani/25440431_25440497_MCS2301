# Test sentence for construct A. '%' is on the same level as '*' and '/'.
# 7 % 3 = 1, then 1 * 2 = 2, then 2 + 1 = 3
# expect ast: (+ (* (% 7 3) 2) 1)
# expect check: OK
# expect static: 3
# expect dynamic: 3
7 % 3 * 2 + 1
