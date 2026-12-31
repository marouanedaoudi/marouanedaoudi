"""Generate the two transport figures with Python, latex and dvisvgm."""
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
import re


def tex(formula, index, cx, cy, scale):
    """Use vector glyphs so GitHub needs no external fonts."""
    with TemporaryDirectory() as tmp:
        Path(tmp, 'eq.tex').write_text(
            r'\documentclass{article}\pagestyle{empty}\begin{document}$'
            + formula + r'$\end{document}')
        run(['latex', '-halt-on-error', 'eq.tex'], cwd=tmp, check=True, capture_output=True)
        run(['dvisvgm', '-n', '-b', 'min', 'eq.dvi'], cwd=tmp, check=True, capture_output=True)
        svg = Path(tmp, 'eq.svg').read_text()
    x,y,w,h = map(float,re.search(r"viewBox='([^']+)'",svg)[1].split())
    body = svg.split('<svg',1)[1].split('>',1)[1].split('</svg>')[0]
    body = re.sub(r"(id='|href='#)", rf"\g<1>eq{index}-", body)
    return f'<g transform="translate({cx} {cy}) scale({scale}) translate({-x-w/2} {-y-h/2})">{body}</g>'


from math import cos, sin, tau

# X0 = B Z, Z standard normal. A is symmetric positive definite, so
# X1 = A X0 is the Brenier coupling to N(0, A B B^T A).
B = ((68, 12), (-34, 24))
A = ((1.3, 1.1), (1.1, 2.0))
assert A[0][0] > 0 and A[0][1] == A[1][0] and A[0][0]*A[1][1] > A[0][1]**2


def apply(matrix, x, y):
    return tuple(a*x+b*y for a,b in matrix)


def point(t, u, radius=1):
    x,y = apply(B, radius*cos(tau*u), radius*sin(tau*u))
    X,Y = apply(A,x,y)
    # Oblique projection. The horizontal displacement is the time axis.
    return (136+528*t+.95*((1-t)*x+t*X), 112-12*t-1.34*((1-t)*y+t*Y))


def ring(t, radius=1):
    return 'M'+' '.join('%.2f,%.2f' % point(t,i/100,radius) for i in range(100))+'Z'


svg = """<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="800" height="294" viewBox="0 0 800 294" color="INK" fill="currentColor">
<title>Bures–Wasserstein geodesic between centred Gaussian measures</title>
<style>
@media (prefers-reduced-motion:no-preference){
.moving{display:inline}
.still{display:none}
}
</style>
"""
parts = [svg, '<g fill="none" stroke="currentColor">']
for i in range(33):
    t = i/32
    edge = i in (0,32)
    parts.append(f'<path d="{ring(t)}" opacity="{1 if edge else .36}" stroke-width="{1.9 if edge else .92}"/>')
for i in range(12):
    a,b = point(0,i/12),point(1,i/12)
    parts.append('<path d="M%.2f,%.2f L%.2f,%.2f" opacity=".34" stroke-width=".92"/>' % (*a,*b))
parts.append('</g>')
# A shared angular parametrisation makes linear path interpolation exact
# at each vertex. Keep a static slice when reduced motion is requested.
parts.append('<g stroke="ACCENT" stroke-width="2.5" fill="ACCENT" fill-opacity=".08">')
parts.append(f'<path class="still" d="{ring(.54)}"/>')
parts.append(f'<path class="moving" display="none" d="{ring(.54)}"><animate attributeName="d" values="{ring(0)};{ring(1)};{ring(0)}" dur="18s" begin="-4.86s" repeatCount="indefinite"/></path>')
parts.append('</g>')
parts.extend([tex(r'\Sigma_0',0,40,120,2.25),tex(r'\Sigma_1',1,756,96,2.25),
              tex(r'\Sigma_t=B_t\Sigma_0 B_t^\top,\qquad B_t=(1-t)I+tA',2,400,232,2.08),
              tex(r'A=\Sigma_0^{-1/2}\bigl(\Sigma_0^{1/2}\Sigma_1\Sigma_0^{1/2}\bigr)^{1/2}\Sigma_0^{-1/2}',3,400,272,2.08),'</svg>'])
for theme, ink, accent in [('', '#23282e', '#0969da'), ('-dark', '#dde2e8', '#4493f8')]:
    Path(__file__).with_name('transport-blue'+theme+'.svg').write_text(
        '\n'.join(parts).replace('INK', ink).replace('ACCENT', accent))
