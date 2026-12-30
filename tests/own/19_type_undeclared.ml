# Type error: y is never declared.
# expect ast: (let x 3 (+ x y))
# expect check: TYPE ERROR: undeclared variable 'y'
let x = 3 in x + y
