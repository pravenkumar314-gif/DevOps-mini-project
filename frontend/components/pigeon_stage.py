import json
import re

import streamlit.components.v1 as components

from frontend.components.pigeon_svg import PIGEON_EMOJI

_MARKDOWN_STRIP_PATTERN = re.compile(r"[*_`#]")

# Flight timing - both legs at the normal, original pace.
_FLIGHT_MS = 1300         # Outbound (pillar -> nest)
_RETURN_FLIGHT_MS = 1300  # Return (nest -> pillar)
_PERCH_LAND_MS = 600      # Wobble-settle after the return flight lands


def strip_markdown_for_preview(text: str) -> str:
    return _MARKDOWN_STRIP_PATTERN.sub("", text)


def render(state: str, answer_text: str = "", height: int = 300):
    words = strip_markdown_for_preview(answer_text).split() if answer_text else []
    preview_words = words[:60]
    words_json = json.dumps(preview_words).replace("</", "<\\/")

    html = f"""
    <div id="stage" class="stage {state}">
      <div class="flight-zone">
        <div class="pillar">
          <div class="perch"></div>
        </div>
        <div class="nest">🪹</div>

        <div class="pigeon-track" id="pigeonTrack">
          <div class="pigeon-flip">
            <span class="envelope" id="envelope"></span>
            <span class="pigeon">{PIGEON_EMOJI}</span>
          </div>
        </div>
      </div>

      <div class="caption" id="caption"></div>
      <div class="scroll" id="scroll"></div>
    </div>
    <style>
      html, body {{
        background: transparent !important;
        margin: 0;
        padding: 0;
      }}
      * {{ box-sizing: border-box; font-family: 'Inter', sans-serif; }}

      .stage {{
        width: 100%;
        min-height: {height - 20}px;
        border-radius: 22px;
        background: linear-gradient(145deg, rgba(26, 22, 18, 0.55), rgba(10, 9, 8, 0.5));
        border: 1px solid rgba(255, 140, 0, 0.22);
        box-shadow: 0 16px 50px rgba(0, 0, 0, 0.20);
        overflow: hidden;
        padding: 14px 18px 16px;
      }}

      .flight-zone {{
        position: relative;
        width: 100%;
        height: 140px;
      }}

      /* --- the one pillar: home base, left side --- */
      .pillar {{
        position: absolute;
        left: 10%;
        bottom: 0;
        width: 10px;
        height: 42px;
        border-radius: 6px;
        background: linear-gradient(180deg, rgba(255, 179, 64, 0.55), rgba(204, 112, 0, 0.30));
        box-shadow: 0 0 12px rgba(204, 112, 0, 0.25);
        transform: translateX(-50%);
      }}
      .pillar .perch {{
        position: absolute;
        top: -5px;
        left: 50%;
        transform: translateX(-50%);
        width: 30px;
        height: 6px;
        border-radius: 4px;
        background: linear-gradient(90deg, rgba(255, 179, 64, 0.65), rgba(204, 112, 0, 0.4));
      }}

      /* --- the one nest: destination, right side --- */
      .nest {{
        position: absolute;
        right: 10%;
        bottom: 0;
        transform: translateX(50%);
        font-size: 2.3rem;
        filter: drop-shadow(0 10px 16px rgba(0,0,0,.35));
      }}
      .stage.idle .nest,
      .stage.thinking .nest {{
        animation: nestBob 3.2s ease-in-out infinite;
      }}
      @keyframes nestBob {{
        0%, 100% {{ transform: translateX(50%) translateY(0); }}
        50% {{ transform: translateX(50%) translateY(-3px); }}
      }}

      /* --- the pigeon --- */
      .pigeon-track {{
        position: absolute;
        left: 10%;
        top: 100px;
        transform: translate(-50%, -50%);
      }}
      .pigeon-flip {{
        position: relative;
      }}
      .pigeon {{
        display: inline-block;
        font-size: 2.1rem;
        filter: drop-shadow(0 8px 16px rgba(255, 140, 0, 0.4)) sepia(1) saturate(5) hue-rotate(-20deg) brightness(1.2);
      }}
      .envelope {{
        display: inline-block;
        position: absolute;
        top: -6px;
        left: -10px;
        font-size: 1.3rem;
        opacity: 0;
        filter: drop-shadow(0 4px 8px rgba(0,0,0,.35));
      }}

      /* idle: resting on the home pillar */
      .stage.idle .pigeon-track {{ left: 10%; top: 100px; }}
      .stage.idle .pigeon {{
        animation: perchBob 3s ease-in-out infinite;
      }}
      @keyframes perchBob {{
        0%, 100% {{ transform: rotate(0deg); }}
        50% {{ transform: rotate(-3deg); }}
      }}

      /* thinking: pillar -> nest, carrying the question, then wait at the nest */
      .stage.thinking .pigeon-flip {{ transform: scaleX(-1); }}
      .stage.thinking .pigeon-track {{
        animation: flyToNest {_FLIGHT_MS}ms cubic-bezier(.4,0,.2,1) forwards,
                   waitAtNest 2.4s ease-in-out {_FLIGHT_MS}ms infinite;
      }}
      .stage.thinking .envelope {{
        animation: carryOutbound {_FLIGHT_MS}ms ease-out forwards;
      }}
      @keyframes flyToNest {{
        0%   {{ left: 10%; top: 100px; transform: translate(-50%,-50%) rotate(0deg) scale(1); }}
        20%  {{ left: 26%; top: 66px;  transform: translate(-50%,-50%) rotate(-14deg) scale(1.06); }}
        55%  {{ left: 50%; top: 22px;  transform: translate(-50%,-50%) rotate(6deg) scale(1.1); }}
        85%  {{ left: 76%; top: 62px;  transform: translate(-50%,-50%) rotate(-8deg) scale(1.03); }}
        100% {{ left: 90%; top: 100px; transform: translate(-50%,-50%) rotate(0deg) scale(1); }}
      }}
      @keyframes waitAtNest {{
        0%, 100% {{ transform: translate(-50%,-50%) translateY(0) rotate(0deg); }}
        50% {{ transform: translate(-50%,-50%) translateY(-3px) rotate(-3deg); }}
      }}
      @keyframes carryOutbound {{
        0%   {{ opacity: 0; transform: scale(.6); }}
        18%  {{ opacity: 1; transform: scale(1); }}
        88%  {{ opacity: 1; transform: scale(1); }}
        100% {{ opacity: 0; transform: scale(.7); }}
      }}

      /* answering: nest -> pillar, carrying the reply, then a settle wobble on landing. */
      .stage.answering .pigeon-track {{
        left: 90%; top: 100px;
        animation: flyToPillar {_RETURN_FLIGHT_MS}ms cubic-bezier(.4,0,.2,1) forwards,
                   perchLand {_PERCH_LAND_MS}ms ease-out {_RETURN_FLIGHT_MS}ms forwards;
      }}
      .stage.answering .envelope::before {{ content: "📩"; }}
      .stage.answering .envelope {{
        animation: carryReply {_RETURN_FLIGHT_MS}ms ease-out forwards;
      }}
      @keyframes flyToPillar {{
        0%   {{ left: 90%; top: 100px; transform: translate(-50%,-50%) rotate(0deg) scale(1); }}
        20%  {{ left: 74%; top: 66px;  transform: translate(-50%,-50%) rotate(12deg) scale(1.06); }}
        55%  {{ left: 50%; top: 22px;  transform: translate(-50%,-50%) rotate(-6deg) scale(1.1); }}
        85%  {{ left: 24%; top: 62px;  transform: translate(-50%,-50%) rotate(8deg) scale(1.03); }}
        100% {{ left: 10%; top: 100px; transform: translate(-50%,-50%) rotate(0deg) scale(1); }}
      }}
      @keyframes perchLand {{
        0%   {{ transform: translate(-50%,-50%) rotate(0deg) scale(1); }}
        30%  {{ transform: translate(-50%,-50%) rotate(4deg) scale(1.05); }}
        60%  {{ transform: translate(-50%,-50%) rotate(-2deg) scale(1.02); }}
        100% {{ transform: translate(-50%,-50%) rotate(0deg) scale(1); }}
      }}
      @keyframes carryReply {{
        0%   {{ opacity: 0; transform: scale(.6); }}
        18%  {{ opacity: 1; transform: scale(1); }}
        88%  {{ opacity: 1; transform: scale(1); }}
        100% {{ opacity: 0; transform: scale(.7); }}
      }}

      .caption {{
        color: #9db6e6;
        font-size: .82rem;
        text-align: center;
        margin-top: 6px;
        min-height: 18px;
      }}

      /* Typing indicator */
      .typing-indicator {{
        display: inline-flex;
        gap: 4px;
        padding: 8px 12px;
        justify-content: center;
      }}
      .typing-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #FF8C00;
        animation: typingPulse 1.4s ease-in-out infinite both;
      }}
      .typing-dot:nth-child(1) {{ animation-delay: -0.32s; }}
      .typing-dot:nth-child(2) {{ animation-delay: -0.16s; }}
      .typing-dot:nth-child(3) {{ animation-delay: 0s; }}
      @keyframes typingPulse {{
        0%, 80%, 100% {{ transform: scale(0.8); opacity: 0.5; }}
        40% {{ transform: scale(1); opacity: 1; }}
      }}

      .scroll {{
        margin-top: 8px;
        max-width: 100%;
        max-height: 90px;
        overflow-y: auto;
        color: #e7edff;
        font-size: .9rem;
        line-height: 1.55;
        text-align: center;
      }}

      .word {{
        display: inline-block;
        opacity: 0;
        transform: translateY(6px);
        transition: opacity .5s ease, transform .5s ease;
        margin-right: .28em;
      }}
      .word.show {{ opacity: 1; transform: translateY(0); }}
    </style>
    <script>
      const captionEl = document.getElementById('caption');
      const scrollEl = document.getElementById('scroll');
      const state = {json.dumps(state)};
      const words = {words_json};
      const FLIGHT_MS = {_FLIGHT_MS};
      const RETURN_FLIGHT_MS = {_RETURN_FLIGHT_MS};
      const PERCH_LAND_MS = {_PERCH_LAND_MS};

      if (state === 'idle') {{
        captionEl.textContent = "Hi, I'm 3PigeonAI. Ask anything about your resume or the job.";
      }}

      if (state === 'thinking') {{
        captionEl.textContent = 'Sending your question to 3Pigeon...';
        setTimeout(() => {{
          captionEl.innerHTML = '<div class="typing-indicator"><span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span></div> 3Pigeon is thinking';
          let dots = 0;
          setInterval(() => {{
            dots = (dots + 1) % 4;
            captionEl.innerHTML = '<div class="typing-indicator"><span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span></div> 3Pigeon is thinking' + '.'.repeat(dots);
          }}, 450);
        }}, FLIGHT_MS);
      }}

      if (state === 'answering') {{
        captionEl.textContent = '3Pigeon is bringing your answer back...';
        // Wait for the full landing sequence (flight + settle wobble), not
        // just the flight, so the answer doesn't start appearing while the
        // pigeon is still mid-wobble.
        setTimeout(() => {{
          captionEl.textContent = "Here's what I found:";
          words.forEach((word, index) => {{
            const span = document.createElement('span');
            span.className = 'word';
            span.textContent = word;
            scrollEl.appendChild(span);
            setTimeout(() => span.classList.add('show'), index * 40);
          }});
        }}, RETURN_FLIGHT_MS + PERCH_LAND_MS);
      }}
    </script>
    """
    components.html(html, height=height, scrolling=False)
