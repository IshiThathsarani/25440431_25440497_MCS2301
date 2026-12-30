# Scoping program 1: a later 'let' binds the name that the function uses.
# static : clamp sees limit = 4,  max(7, 4) % 10 = 7, and 7 + 25 = 32
# dynamic: clamp sees limit = 25, max(7, 25) % 10 = 5, and 5 + 25 = 30
# expect ast: (let limit 4 (fun clamp n (% (max n limit) 10) (let limit 25 (+ (call clamp 7) limit))))
# expect check: OK
# expect static: 32
# expect dynamic: 30
let limit = 4 in
let fun clamp(n) = max(n, limit) % 10 in
let limit = 25 in
clamp(7) + limit
