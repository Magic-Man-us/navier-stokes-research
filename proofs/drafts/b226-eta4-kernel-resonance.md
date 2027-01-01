# B226 draft: eta-four kernel rescue and its fourth-order resonance

## Status and scope

**EXACT LOCAL RESONANCE THEOREM WITH A SHARP SOBOLEV BOUNDARY.**  B225's
minimal odd planar chain produces an `eta=5` streamwise coefficient from the
smooth planar `eta=3` correction.  B226 tests the smallest kernel rescue: add
a real streamwise `eta=4` coefficient and use the existing planar `eta=1`
field to return to `eta=5`.

At every simple zero of the planar vertical coefficient `W`, smooth local
solvability has one fourth-order compatibility condition.  Failure forces a
`W^4 log|W|` term.  That term is excluded from the declared state space only
for `s>=5/2`; it remains in `H^(s+2)` for `3/2<s<5/2`.  The point-layer
profile gives two comfortably nonzero numerical values of the resonant
coefficient, but those signs are reconnaissance, not certified theorem
evidence.

The note concerns only the displayed `Q3/H4` rescue equation.  Other
streamwise harmonics, simultaneous nonlinear sources, and larger finite or
infinite chains are not classified.  Nothing below is a stationary root,
quartic theorem, branch, trajectory, regularity theorem, or Clay claim.

## 1. Exact eta-five rescue equation

Use the real phase convention of B223--B225.  Let

\[
 H_2=h,
 \qquad
 Q_1=W(z)=B\sin\vartheta(z),
\tag{1}
\]

where `H2` is the constant streamwise `eta=2` kernel coefficient and `Q1`
is the planar vertical `eta=1` coefficient.  B225's smooth planar `eta=3`
compensator is

\[
 Q_3=-W R,
 \qquad
 R=1-2\frac{q^2}{B^2},
\tag{2}
\]

where `q=Q2` is the B218 planar vertical response.

Interaction of `Q3` with `H2` produces the positive `eta=5` coefficient

\[
 T_5=-\frac{2h}{3}Q_3'.
\tag{3}
\]

Add a real streamwise `eta=4` kernel coefficient `H4(z)`.  The general
convolution formula

\[
 \mathcal C_{p,r}=Q_pH_r'-\frac rpQ_p'H_r
\tag{4}
\]

gives the `Q1/H4` output

\[
 C_5=WH_4'-4W'H_4.
\tag{5}
\]

Therefore exact cancellation of (3) by this one new interaction is
equivalent to

\[
 \boxed{
 WH_4'-4W'H_4=\frac{2h}{3}Q_3'.
 }
\tag{6}
\]

This sign follows directly from `C5+T5=0`.  Leray does not alter the
streamwise `xi=0` coefficient.

The same `H4` also creates the conjugate-difference `eta=3` coefficient

\[
 C_3^{(4)}=WH_4'+4W'H_4,
\tag{7}
\]

and its interaction with the planar `eta=2` channel creates `eta=2,6`.
Equation (6) is therefore only one equation in the enlarged support, not a
closure.

## 2. Local-coordinate reduction

Let `z0` be a simple zero of `W`:

\[
 W(z_0)=0,
 \qquad
 W'(z_0)\ne0.
\tag{8}
\]

Then

\[
 w=W(z)
\tag{9}
\]

is a smooth local coordinate.  Regard `R` and `H4` as functions of `w`.
Since `Q3=-wR(w)`,

\[
 Q_3'=-W'\left(R+wR_w\right).
\tag{10}
\]

Dividing (6) by the nonzero `W'` gives

\[
 \boxed{
 w\partial_wH_4-4H_4
 =-\frac{2h}{3}\left(R+w\partial_wR\right).
 }
\tag{11}
\]

This is a regular-singular scalar equation whose only noninvertible monomial
is `w^4`.

## 3. Resonance theorem

Expand formally at `w=0`:

\[
 R(w)=\sum_{n\ge0}r_nw^n,
 \qquad
 H_4(w)=\sum_{n\ge0}c_nw^n.
\tag{12}
\]

Substitution into (11) gives the exact recurrence

\[
 \boxed{
 (n-4)c_n=-\frac{2h}{3}(n+1)r_n.
 }
\tag{13}
\]

For `n!=4` this determines `c_n`.  At `n=4`, smooth solvability requires

\[
 \boxed{r_4=0}
\tag{14}
\]

when `h!=0`.  Conversely, if `R` is smooth and (14) holds, the recurrence or
the integrating-factor formula constructs a smooth local solution, with the
homogeneous coefficient `c4` free.

If `r4!=0`, the resonant forcing coefficient is

\[
 -\frac{2h}{3}(4+1)r_4=-\frac{10h}{3}r_4.
\tag{15}
\]

Since

\[
 (w\partial_w-4)(w^4\log|w|)=w^4,
\tag{16}
\]

every distributional local solution contains the forced term

\[
 \boxed{
 -\frac{10h}{3}r_4\,w^4\log|w|.
 }
\tag{17}
\]

Adding the smooth homogeneous solution `Cw^4` cannot remove it.

## 4. Invariant form and amplitude scaling

The coefficient in (14) is independent of how the original vertical
coordinate parametrizes the simple zero.  Put

\[
 D_W=\frac1{W'}\frac d{dz}.
\tag{18}
\]

Because `R=1-2q^2/B^2`,

\[
 \boxed{
 r_4=-\frac1{12B^2}
 \left[D_W^4(q^2)\right]_{z=z_0}.
 }
\tag{19}
\]

Equivalently, writing subscripts `w` for `D_W`,

\[
 \boxed{
 r_4=-\frac1{6B^2}
 \left(
 q q_{wwww}+4q_wq_{www}+3q_{ww}^2
 \right)_{w=0}.
 }
\tag{20}
\]

Let

\[
 \sigma=\cos\vartheta(z_0)\in\{\mathord\pm1\},
 \qquad
 y=\frac{\sigma W}{B}.
\tag{21}
\]

Then `y` is orientation-normalized and

\[
 \boxed{
 r_4=-\frac1{12B^6}
 \left[\partial_y^4(q^2)\right]_{y=0}.
 }
\tag{22}
\]

The fourth derivative removes the sign `sigma`; for a fixed phase and fixed
`q`, the coefficient scales as `B^(-6)`.  Equations (19)--(22) also make
clear that a numerical value of `r4` must state the chosen `B`
normalization.

For reproducibility, if `g=q^2`, `p=W'`, and primes denote `z` derivatives,
then

\[
 \begin{aligned}
 D_W^4g={}&\frac{g^{(4)}}{p^4}
 -\frac{6g^{(3)}p'}{p^5}
 -\frac{4g''p''}{p^5}
 +\frac{15g''(p')^2}{p^6}\\
 &-\frac{g'p^{(3)}}{p^5}
 +\frac{10g'p'p''}{p^6}
 -\frac{15g'(p')^3}{p^7}.
 \end{aligned}
\tag{23}
\]

This is the formula used in the reconnaissance below.

## 5. Sharp Sobolev boundary

With a smooth cutoff near `w=0`,

\[
 \chi(w)w^4\log|w|\in H^t(\mathbb R)
 \quad\Longleftrightarrow\quad
 t<\frac92.
\tag{24}
\]

One way to see the threshold is that its Fourier transform has leading
decay `|xi|^(-5)`; the weighted square integral converges exactly when
`2t-10<-1`.  Smooth changes of coordinate preserve this local Sobolev
regularity.

The stationary-root state space is `X=H^(s+2)`.  Hence nonzero `r4` has the
sharp consequence

\[
 \boxed{
 \begin{array}{ll}
 s\ge5/2:&\text{no local }X\text{ solution of (6)},\\
 3/2<s<5/2:&w^4\log|w|\in X,\text{ so (14) is not an }X\text{ obstruction}.
 \end{array}
 }
\tag{25}
\]

At `s=5/2`, the endpoint `H^(9/2)` membership fails.  The small amplitude
of the logarithmic coefficient does not change membership.

This boundary prevents promotion of a nonzero numerical `r4` into a
full-range no-go.

## 6. Point-layer reconnaissance

Use B225's normalized point-layer response

\[
 q_0(x)=\frac\pi5\left[
 \frac{\sinh(\sqrt{3/2}(\pi-x))}
 {\sinh(\sqrt{3/2}\pi)}
 -\frac{\sinh(2(\pi-x))}{\sinh(2\pi)}
 \right]
\tag{26}
\]

for `0<x<2pi`, together with `AB=3/550` and the exact stress-zero phases
`theta0=+-pi/4`.  Direct floating evaluation of the closed form, its
derivatives, and (23) gives the following candidate simple zeros:

```text
theta0=+pi/4:
  x0 = 0.22810110266147104
  theta(x0) = 0
  theta'(x0) = -9.228737187799245
  r4 at B=1 = +0.0024786048474566393

theta0=-pi/4:
  x0 = 0.34872505512314933
  theta(x0) = -pi
  theta'(x0) = -16.741683779787536
  r4 at B=1 = +0.00024513616712931084
```

Both candidate zeros are simple and both displayed values are far from
floating zero.  They are **numerical reconnaissance only**: no interval
enclosure of the zero, phase integral, or fourth derivative is supplied in
this packet.  Therefore B226 does not claim a certified nonzero `r4` for the
point-layer profile or its finite-width perturbations.

## 7. Exact counterexample to a universal obstruction

The resonance is profile-dependent.  If

\[
 R(w)\equiv R_0
\tag{27}
\]

is constant, then `r4=0`, `Q3=-R0 W`, and (6) has the smooth local and
global solution

\[
 \boxed{
 H_4=\frac{hR_0}{6}+C W^4.
 }
\tag{28}
\]

Indeed, the constant term gives `-4W'(hR0/6)=-(2h/3)R0W'`, exactly the
right side, and `W^4` is homogeneous.  Thus no algebraic theorem can assert
resonance for every `Q3=-WR` profile.

## 8. Beta and component boundary

The pole or logarithm occurs in the streamwise `eta=5` equation.  A planar
`eta=5` coefficient `Q5` contributes to that equation through the base term
`f'Q5`, but

\[
 \beta(L-\lambda)Q_5
\tag{29}
\]

is planar and does not enter the streamwise component.  Thus beta multiplying
the minimal planar `Q5` does not regularize the B225/B226 streamwise
transmission equation.

This is not a statement that beta can never help a larger system.  Adding a
streamwise `eta=5` state gives a streamwise
`beta(L-lambda)H5` term, and other nonlinear `eta=5` sources can change the
right side of (6).  Either modification can alter the local compatibility
condition and remains open.

## 9. Result and next gate

For the minimal `Q3/H4` rescue:

1. exact cancellation is the scalar regular-singular equation (6);
2. every simple zero of `W` carries the smooth compatibility condition
   `r4=0`;
3. nonzero `r4` forces the coefficient (17), excluding `X` precisely for
   `s>=5/2`;
4. point-layer floating evaluation suggests nonzero `r4` for both exact
   stress phases, but this is not certified;
5. constant `R` is an exact smooth counterexample to any universal
   resonance claim.

The next falsifiable gates are a rigorous interval enclosure of one
point-layer `r4`, followed by either a low-regularity analysis of the
admissible logarithmic correction or a simultaneous `eta=5` system which
cancels the resonant trace.

## Truth boundary

- Equations (3)--(23), (27)--(29) are exact for the displayed local rescue.
- Equation (24) is the sharp one-dimensional Sobolev membership statement.
- The point-layer values in Section 6 are non-load-bearing floating
  reconnaissance and have not been interval-certified.
- The direct `X` exclusion holds only for `s>=5/2`; the lower half of the
  B213 range remains open even if `r4` is nonzero.
- Additional streamwise states, nonlinear sources, coupled trace
  cancellation, and finite or infinite larger closures remain open.
- No stationary root, branch, local isolation, quartic theorem, trajectory,
  regularity, Clay, or novelty claim is made.
