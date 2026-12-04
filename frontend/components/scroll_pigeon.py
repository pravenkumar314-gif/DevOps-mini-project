import streamlit.components.v1 as components


def render():
    """A floating pigeon button fixed at the bottom-right corner.

    Injects itself directly into the parent document (not just this
    component's own iframe), so it survives Streamlit reruns instead of
    being torn down and rebuilt every script pass. Click toggles between
    scrolling down to the latest answer and back up to the top, with a
    wing-flap animation on each trip.
    """
    html = """
    <script>
    (function() {
        const doc = window.parent.document;
        if (doc.getElementById('pigeon-scroll-fab')) return;  // already injected

        const style = doc.createElement('style');
        style.id = 'pigeon-scroll-style';
        style.textContent = `
            #pigeon-scroll-fab {
                position: fixed;
                right: 28px;
                bottom: 28px;
                width: 60px;
                height: 60px;
                border-radius: 50%;
                border: 1px solid rgba(255,140,0,.35);
                background: linear-gradient(145deg, rgba(26,22,18,.95), rgba(10,9,8,.95));
                box-shadow: 0 16px 40px rgba(0,0,0,.4), 0 0 0 1px rgba(255,140,0,.1);
                cursor: pointer;
                z-index: 999999;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: transform .25s cubic-bezier(.4,0,.2,1), box-shadow .25s ease;
                backdrop-filter: blur(6px);
            }
            #pigeon-scroll-fab:hover {
                transform: translateY(-4px) scale(1.05);
                box-shadow: 0 22px 48px rgba(255,140,0,.4);
                border-color: rgba(255,140,0,.6);
            }
            #pigeon-scroll-fab svg { width: 32px; height: 32px; display: block; }
            #pigeon-scroll-fab svg { animation: fabIdle 3.4s ease-in-out infinite; }
            @keyframes fabIdle {
                0%, 100% { transform: translateY(0) rotate(0deg); }
                50% { transform: translateY(-2px) rotate(-2deg); }
            }
            #pigeon-scroll-fab.flap .wing-left { animation: flapL .55s ease-in-out 3; }
            #pigeon-scroll-fab.flap .wing-right { animation: flapR .55s ease-in-out 3; }
            #pigeon-scroll-fab.flap svg { animation: none; }
            @keyframes flapL {
                0%, 100% { transform: rotate(0deg); }
                50% { transform: rotate(-30deg); }
            }
            @keyframes flapR {
                0%, 100% { transform: rotate(0deg); }
                50% { transform: rotate(30deg); }
            }
            .pigeon-fab-badge {
                position: absolute;
                bottom: -3px;
                right: -3px;
                width: 22px;
                height: 22px;
                border-radius: 50%;
                background: linear-gradient(135deg, #FF8C00, #CC7000);
                color: white;
                font-size: 12px;
                font-weight: 700;
                display: flex;
                align-items: center;
                justify-content: center;
                border: 2px solid rgba(10,9,8,.95);
            }
        `;
        doc.head.appendChild(style);

        const btn = doc.createElement('button');
        btn.id = 'pigeon-scroll-fab';
        btn.setAttribute('aria-label', 'Scroll to latest answer');
        btn.innerHTML = `
            <svg viewBox="0 0 100 60" xmlns="http://www.w3.org/2000/svg">
                <g class="wing wing-left" style="transform-origin: 50px 30px;">
                    <path d="M50 30 C34 8, 10 4, 2 14 C14 18, 30 26, 44 34 Z" fill="#FFB340"/>
                </g>
                <g class="wing wing-right" style="transform-origin: 50px 30px;">
                    <path d="M50 30 C66 8, 90 4, 98 14 C86 18, 70 26, 56 34 Z" fill="#FF8C00"/>
                </g>
                <ellipse cx="50" cy="34" rx="9" ry="14" fill="#FF9F00"/>
                <circle cx="50" cy="20" r="6" fill="#FFD580"/>
            </svg>
            <span class="pigeon-fab-badge">↓</span>
        `;
        doc.body.appendChild(btn);

        let goingDown = true;

        function getScrollContainer() {
            const selectors = ['section.main', '[data-testid="stAppViewContainer"]', '[data-testid="stMain"]', '.main'];
            for (const sel of selectors) {
                const el = doc.querySelector(sel);
                if (el && el.scrollHeight > el.clientHeight + 40) return el;
            }
            return doc.scrollingElement || doc.documentElement;
        }

        btn.addEventListener('click', function() {
            const container = getScrollContainer();
            const target = goingDown ? container.scrollHeight : 0;
            container.scrollTo({ top: target, behavior: 'smooth' });

            btn.classList.add('flap');
            setTimeout(() => btn.classList.remove('flap'), 1700);

            goingDown = !goingDown;
            btn.querySelector('.pigeon-fab-badge').textContent = goingDown ? '↓' : '↑';
            btn.setAttribute('aria-label', goingDown ? 'Scroll to latest answer' : 'Scroll to top');
        });
    })();
    </script>
    """
    components.html(html, height=1, width=1)
