import Link from "next/link";
import { Arrow } from "@/components/SiteChrome";

export default function NotFound() {
  return (
    <main id="main" tabIndex={-1} className="not-found-page section-wrap">
      <div className="not-found-card">
        <p className="eyebrow">404 · Page not found</p>
        <h1>This page isn’t here.</h1>
        <p className="not-found-intro">
          The link may have moved or been mistyped. Jump back to the interactive Floating Lyrics
          overview or one of the Android guides below.
        </p>
        <div className="not-found-actions">
          <Link href="/" className="not-found-primary pressable">
            Back to overview
            <Arrow />
          </Link>
          <Link href="/setup/" className="article-link-pill pressable">
            Android setup guide <span aria-hidden="true">→</span>
          </Link>
          <Link href="/lrc/" className="article-link-pill pressable">
            LRC &amp; .elrc guide <span aria-hidden="true">→</span>
          </Link>
          <Link href="/support/" className="article-link-pill pressable">
            Support <span aria-hidden="true">→</span>
          </Link>
        </div>
      </div>
    </main>
  );
}
