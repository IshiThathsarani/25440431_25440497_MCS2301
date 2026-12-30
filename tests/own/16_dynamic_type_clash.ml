# The type checker works with static scoping. Under dynamic scoping 'next'
# finds step = true at the call, so the '+' inside it fails at run time.
# expect ast: (let step 1 (fun next n (+ n step) (let step true (if step (call next 1) 0))))
# expect check: OK
# expect static: 2
# expect dynamic: RUNTIME ERROR: '+' needs an integer
let step = 1 in
let fun next(n) = n + step in
let step = true in
if step then next(1) else 0
