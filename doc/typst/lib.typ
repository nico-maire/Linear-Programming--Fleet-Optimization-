
#let create_indexed_set(base_letter, count) = {
  $
    { #base_letter
  _1, #base_letter
  _2, ..., #base_letter
  _#count }
  $
}

// --- FUNCIONES GENERADORAS ---

#let objective_function(type, formula, label) = {
  math.equation(
    block: true,
    $ #if type == "min" { "min" } else { "max" } z = #formula $
  )
}

#let constraint(formula, label) = {
  math.equation(
    block: true,
    $#formula$
  )
}

// --- DEFINICIONES DE ECUACIONES ---

// -- Modelo 1: Básico --
#let fn_obj_modelo1 = objective_function(
  "min",
  $sum_(i = 1)^(m=5) sum_(j = 1)^(n=5) c_(i,j) dot x_(i,j)$,
  "eq:fn_obj1"
)
#let rest_modelo1_1 = constraint(
  $forall i in T={1,2,...,5}, sum_(j = 1)^(n=5) x_(i,j) <= 1$, "eq:rest1_1"
)
#let rest_modelo1_2 = constraint(
  $forall j in A={1,2,...,5}, sum_(i = 1)^(m=5) x_(i,j) <= 1$, "eq:rest1_2"
)
#let rest_modelo1_3 = constraint(
  $x_(i,j) in {0,1}$, "eq:rest1_3"
)

// -- Modelo 2: Minimización de Averías --
// (Define aquí las ecuaciones del modelo 2...)
#let fn_obj_modelo2 = objective_function(
  "min",
  $sum_(i = 1)^m k^d dot d_i dot x_i + k^p dot p_i dot (1 - x_i)$,
  "eq:fn_obj1"
)

#let rest_modelo2_1 = constraint(
  $sum_(i = 1)^m x_i <= n $, "eq:rest1_1"
)
#let rest_modelo2_2 = constraint(
  $x_i in {0,1} $, "eq:rest1_1"
)

// -- Modelo 3: Maximización de Satisfacción --
/* opcion1
#let fn_obj_modelo3 = objective_function(
  "min",
  $sum_(i=1)^n sum_(k=1)^m sum_(l=1)^m c_(k,l) dot y_(i,k,l)$,
  "eq:fn_obj3"
)
*/
#let fn_obj_modelo3 = objective_function(
  "min",
  $sum_(i=1)^n sum_((k,l) in P) c_(k,l) dot y_(i,k,l)$,
  "eq:fn_obj3"
)

#let rest_modelo3_1 = constraint(
  $ forall k in A, sum_(i=1)^n sum_(j=1)^u x_(i,j,k) = 1$, "eq:rest1_1"
)
#let rest_modelo3_2 = constraint(
  $ forall i in F,forall j in T, sum_(k=1)^m x_(i,j,k) <= o_(i,j)$, "eq:rest1_1"
)
#let rest_modelo3_3 = constraint(
  $ y_(i,k,l) <= sum_(j=1)^u x_(i,j,k),  forall i in F, forall (k,l) in P $, "eq:rest1_1"
)
#let rest_modelo3_4 = constraint(
  $ y_(i,k,l) <= sum_(j=1)^u x_(i,j,l), forall i in F, forall (k,l) in P  $, "eq:rest1_1"
)
#let rest_modelo3_5 = constraint(
  $ y_(i,k,l) >= sum_(j=1)^u x_(i,j,k) + sum_(j=1)^u x_(i,j,l) - 1,\ forall i in F, forall (k,l) in P $, "eq:rest1_1"
)
#let rest_modelo3_6 = constraint(
  $ x_(i,j,k) in {0,1} forall i,j,k\
  y_(i,k,l) in {0,1} forall i,k,l$, "eq:rest1_1"
)


#let c_matrix = constraint(
  $ C = (c_(i,j))_(i,j=1)^m | c_(i,j) = c_(j,i), forall i,j in  m and c_(i,j) >= 0$, "eq:c_matrix"
)


