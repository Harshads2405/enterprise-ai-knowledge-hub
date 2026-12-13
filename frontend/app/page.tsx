import Link from "next/link";

import Icon from "@/components/ui/Icon";

const capabilities = [
  { title: "Grounded answers", description: "Get responses grounded in your organization’s approved knowledge base." },
  { title: "Document intelligence", description: "Upload, organize, and monitor the documents that power your workspace." },
  { title: "Operational workflows", description: "Use an AI assistant designed to support repeatable enterprise work." },
];

export default function HomePage() {
  return (
    <main className="landing-page">
      <nav className="landing-nav" aria-label="Landing page navigation">
        <Link className="landing-brand" href="/">
          <span className="landing-brand-mark">E</span>
          <span>Enterprise AI Copilot</span>
        </Link>
        <div className="landing-nav-actions">
          <Link className="landing-nav-link" href="#capabilities">Capabilities</Link>
          <Link className="ui-button ui-button-secondary ui-button-sm" href="/login">Sign in</Link>
        </div>
      </nav>

      <section className="landing-hero">
        <div className="landing-hero-copy">
          <span className="landing-eyebrow">Enterprise AI platform</span>
          <h1>Turn enterprise knowledge into confident action.</h1>
          <p>A secure knowledge and operations copilot for finding answers, understanding documents, and moving work forward with trusted context.</p>
          <div className="landing-hero-actions">
            <Link className="ui-button ui-button-primary ui-button-lg" href="/login">Open your workspace <span aria-hidden="true">→</span></Link>
            <Link className="landing-text-link" href="#capabilities">Explore capabilities</Link>
          </div>
          <div className="landing-trust-line"><span className="landing-status-dot" /> Built for organization-scoped, source-aware answers</div>
        </div>

        <div className="landing-hero-visual" aria-label="Enterprise copilot preview">
          <div className="landing-orb landing-orb-one" />
          <div className="landing-orb landing-orb-two" />
          <div className="landing-preview-card">
            <div className="landing-preview-topbar">
              <span className="landing-preview-brand"><span>AI</span> Copilot</span>
              <span className="landing-preview-live"><i /> Live workspace</span>
            </div>
            <div className="landing-preview-content">
              <span className="landing-preview-label">Knowledge workspace</span>
              <h2>What can we help you find?</h2>
              <div className="landing-preview-search"><Icon name="search" width={17} height={17} /><span>Ask about policies, processes, or documents...</span></div>
              <div className="landing-preview-chips"><span>HR policies</span><span>Operations</span><span>Source citations</span></div>
            </div>
          </div>
        </div>
      </section>

      <section className="landing-capabilities" id="capabilities">
        <div className="landing-section-heading"><span className="landing-eyebrow">One connected workspace</span><h2>Designed for useful answers, not just clever ones.</h2></div>
        <div className="landing-capability-grid">
          {capabilities.map((capability, index) => (
            <article className="landing-capability-card" key={capability.title}>
              <span className="landing-capability-number">0{index + 1}</span><h3>{capability.title}</h3><p>{capability.description}</p>
            </article>
          ))}
        </div>
      </section>

      <footer className="landing-footer"><span>Enterprise AI Copilot</span><span>Knowledge &amp; Operations</span></footer>
    </main>
  );
}
