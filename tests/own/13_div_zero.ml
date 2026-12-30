# Run-time error. The checker cannot know that d is zero, so check says OK.
# expect ast: (let d (- 5 5) (/ 10 d))
# expect check: OK
# expect static: RUNTIME ERROR: division by zero
# expect dynamic: RUNTIME ERROR: division by zero
let d = 5 - 5 in 10 / d
