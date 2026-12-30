# Scoping program 2: the PARAMETER of the caller has the same name as an
# outer variable. There is no second 'let' this time.
# static : addBase sees base = 100, so 105 + 105 = 210
# dynamic: addBase sees base = 5 (the parameter of twice), so 10 + 10 = 20
# expect ast: (let base 100 (fun addBase n (+ n base) (fun twice base (+ (call addBase base) (call addBase base)) (call twice 5))))
# expect check: OK
# expect static: 210
# expect dynamic: 20
let base = 100 in
let fun addBase(n) = n + base in
let fun twice(base) = addBase(base) + addBase(base) in
twice(5)
