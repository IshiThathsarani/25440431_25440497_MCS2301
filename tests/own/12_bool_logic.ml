# Boolean result that uses both constructs, and the or / and / not levels.
# a = (7 % 2 == 1) = true and b = (max(3, 9) < 5) = false
# expect ast: (let a (== (% 7 2) 1) (let b (< (max 3 9) 5) (or (and a (not b)) false)))
# expect check: OK
# expect static: true
# expect dynamic: true
let a = 7 % 2 == 1 in
let b = max(3, 9) < 5 in
a and not b or false
