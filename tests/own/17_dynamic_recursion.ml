# Functions are not recursive: inside the second f, the name f is the FIRST f.
# Dynamic scoping breaks this. The body runs in the environment of the call,
# and there f is the second f, so it keeps calling itself.
# expect ast: (fun f n (+ n 1) (fun f n (* (call f n) 2) (call f 3)))
# expect check: OK
# expect static: 8
# expect dynamic: RUNTIME ERROR: recursion limit exceeded
let fun f(n) = n + 1 in
let fun f(n) = f(n) * 2 in
f(3)
