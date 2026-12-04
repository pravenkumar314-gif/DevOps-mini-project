import streamlit.components.v1 as components


def render():
    """Pointer-driven 3D tilt for every bordered card.

    Tracks the cursor position over each st.container(border=True) card and
    tilts it in 3D toward the pointer (a "gesture" interaction, not just a
    static hover state). Re-scans for new cards on each call since
    Streamlit reruns replace the DOM nodes but this script only needs to
    attach once - it's idempotent via the injected marker check.
    """
    html = """
    <script>
    (function() {
        const doc = window.parent.document;
        if (doc.getElementById('pigeon-tilt-style')) {
            attachTilt(doc);
            return;
        }

        const style = doc.createElement('style');
        style.id = 'pigeon-tilt-style';
        style.textContent = `
            [data-testid="stVerticalBlockBorderWrapper"] {
                transform-style: preserve-3d;
                perspective: 1000px;
                will-change: transform;
            }
        `;
        doc.head.appendChild(style);
        attachTilt(doc);
        attachHeroParallax(doc);

        // Streamlit reruns swap DOM nodes out from under us, so keep
        // re-attaching to any card that doesn't have a listener yet.
        setInterval(() => { attachTilt(doc); attachHeroParallax(doc); }, 1500);
    })();

    function attachTilt(doc) {
        const cards = doc.querySelectorAll('[data-testid="stVerticalBlockBorderWrapper"]:not([data-tilt-bound])');
        cards.forEach((card) => {
            card.setAttribute('data-tilt-bound', '1');
            card.addEventListener('mousemove', (e) => {
                const rect = card.getBoundingClientRect();
                const x = (e.clientX - rect.left) / rect.width - 0.5;
                const y = (e.clientY - rect.top) / rect.height - 0.5;
                const tiltX = (-y * 6).toFixed(2);
                const tiltY = (x * 6).toFixed(2);
                card.style.transform = `perspective(1000px) rotateX(${tiltX}deg) rotateY(${tiltY}deg) translateY(-2px)`;
            });
            card.addEventListener('mouseleave', () => {
                card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateY(0)';
            });
        });
    }

    function attachHeroParallax(doc) {
        // The 3D emblem tilts toward the cursor from anywhere on the page,
        // not just on direct hover - it's the hero centerpiece, so it
        // should feel alive at a distance. Applied to the outer .hero-3d
        // wrapper (not .hero-3d-inner, which owns its own continuous spin
        // keyframe animation) so the two transforms don't fight each other.
        const hero = doc.querySelector('.hero-3d');
        if (!hero || hero.hasAttribute('data-parallax-bound')) return;
        hero.setAttribute('data-parallax-bound', '1');
        doc.addEventListener('mousemove', (e) => {
            const rect = hero.getBoundingClientRect();
            const cx = rect.left + rect.width / 2;
            const cy = rect.top + rect.height / 2;
            const halfW = doc.documentElement.clientWidth / 2 || 1;
            const halfH = doc.documentElement.clientHeight / 2 || 1;
            const dx = (e.clientX - cx) / halfW;
            const dy = (e.clientY - cy) / halfH;
            const rx = Math.max(-8, Math.min(8, -dy * 8));
            const ry = Math.max(-8, Math.min(8, dx * 8));
            hero.style.transform = `rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg)`;
        });
    }
    </script>
    """
    components.html(html, height=1, width=1)
