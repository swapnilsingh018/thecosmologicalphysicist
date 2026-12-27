"""Builder for Password-Protected Periastra CoolOps Executive Vault (coolops-vault.html)."""

from .common import *


def build_coolops_vault():
    body = """
    <section class="page-head private-head cv-shell" data-cv-gate>
      <div class="wrap">
        <div class="cv-gate">
          <div class="cv-sec-badge">Zero-Knowledge Security &middot; PBKDF2-HMAC-SHA256 (600,000 rounds) + AES-256-GCM</div>
          <h1>Periastra CoolOps v3.0 Confidential Dossier</h1>
          <p class="lede">Encrypted archive housing the reworked v3.0.0 LaTeX Technical Treatise PDF, 11-Slide Executive Pitch Deck, 16-Case 3D OpenFOAM v2406 V&amp;V Report PDF (115/115 tests, 6/6 OT FAT), interactive monograph, and live dynamical simulators.</p>
          <form class="private-form" data-cv-form autocomplete="off">
            <label for="cv-pw">Vault Access Passphrase</label>
            <div class="cv-input-row">
              <input id="cv-pw" type="password" required minlength="12" autocomplete="current-password" placeholder="Enter confidential passphrase…">
              <button class="btn btn-primary" type="submit">Decrypt Vault</button>
            </div>
            <p class="cv-status" data-cv-status aria-live="polite"></p>
          </form>
          <p class="private-request">Need an executive clearance passphrase? <a href="contact.html?area=CoolOps%20Confidential%20Vault&amp;timeline=Immediate&amp;summary=Requesting%20passphrase%20access%20for%20the%20encrypted%20Periastra%20CoolOps%20Technical%20Dossier%2C%20Treatise%20PDF%2C%20and%20Executive%20Deck.#inquire">Request authorization →</a> · Looking for public telemetry? <a href="coolops.html">Open CoolOps Control Room →</a></p>
          <div class="cv-specs-grid" aria-label="Contents protected inside encrypted vault">
            <article class="cv-spec-card">
              <h3>v3.0.0 LaTeX PDFs &amp; 11-Slide Deck</h3>
              <p>Direct inline viewing &amp; encrypted download for the reworked LaTeX Treatise, Pitch Deck, and 16-Case OpenFOAM V&amp;V Report.</p>
            </article>
            <article class="cv-spec-card">
              <h3>First-Principles Monograph</h3>
              <p>Infinite-scrolling interactive walkthrough spanning plain intuition to 3D FVM-CHT &amp; Control Barriers.</p>
            </article>
            <article class="cv-spec-card">
              <h3>4 Dynamical Simulators</h3>
              <p>Live sliders driving 3D conduction, fold collapse cliffs, 18-rack MGX manifolds &amp; RK2 transients.</p>
            </article>
            <article class="cv-spec-card">
              <h3>RAM-Only Cryptographic Wipe</h3>
              <p>No cleartext bytes stored on server; 15-minute auto-lock revokes all decrypted memory &amp; Blob URLs.</p>
            </article>
          </div>
        </div>
      </div>
    </section>

    <div data-cv-stage hidden>
      <div class="cv-topbar">
        <div class="wrap">
          <div class="cv-topbar-inner">
            <span class="cv-topbar-meta" data-cv-meta>Confidential Review</span>
            <div style="display:flex;align-items:center;gap:.8rem;flex-wrap:wrap">
              <span style="font-size:.78rem;color:var(--ink-2);font-family:monospace" data-cv-timer>Auto-lock 15:00</span>
              <button class="btn" type="button" onclick="window.print()">Print Monograph</button>
              <button class="btn btn-primary" type="button" data-cv-lock>Lock &amp; Wipe RAM</button>
            </div>
          </div>
          <div class="cv-progress-rail"><div class="cv-progress-fill" data-cv-progress></div></div>
        </div>
      </div>

      <div class="wrap">
        <div class="cv-layout">
          <aside class="cv-toc" aria-label="Confidential Monograph Contents">
            <p class="cv-toc-title">Monograph Chapters (00–13)</p>
            <div data-cv-toc></div>
          </aside>
          <div class="cv-book" data-cv-book></div>
        </div>
      </div>
    </div>
    """

    extra = (
        f'\n  <link rel="stylesheet" href="assets/v3/coolops-vault.css?v={v("assets/v3/coolops-vault.css")}">'
        f'\n  <script defer src="assets/v3/coolops-vault.js?v={v("assets/v3/coolops-vault.js")}"></script>'
    )
    page(
        "coolops-vault.html",
        body,
        title=f"Periastra CoolOps Confidential Vault | {NAME}",
        description="Zero-knowledge encrypted Periastra CoolOps v3.0.0 executive dossier, LaTeX technical treatise, 11-slide pitch deck, 16-case OpenFOAM V&V report, and dynamical simulations.",
        noindex=True,
        extra=extra,
    )
