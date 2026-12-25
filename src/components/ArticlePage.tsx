import Link from "next/link";
import type { Article, ArticleText } from "@/content/articles";
import { SITE } from "@/content/site";

function InlineText({ text }: { text: ArticleText }) {
  if (typeof text === "string") return text;
  return text.map((part, index) => {
    if (typeof part === "string") return part;
    if ("code" in part) return <code key={index}>{part.code}</code>;
    return <strong key={index}>{part.emphasis}</strong>;
  });
}

export function ArticlePage({
  article,
  canonicalPath,
}: {
  article: Article;
  canonicalPath?: string;
}) {
  const breadcrumbJsonLd = canonicalPath
    ? {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        itemListElement: [
          {
            "@type": "ListItem",
            position: 1,
            name: SITE.name,
            item: `${SITE.url}/`,
          },
          {
            "@type": "ListItem",
            position: 2,
            name: article.eyebrow,
            item: `${SITE.url}${canonicalPath}`,
          },
        ],
      }
    : null;

  return (
    <main id="main" tabIndex={-1}>
      <header className="article-hero">
        <p className="eyebrow">{article.eyebrow}</p>
        <h1>{article.title}</h1>
        <p className="article-intro">{article.intro}</p>
        {article.lastUpdated && (
          <p className="article-updated">
            Last updated:{" "}
            <time dateTime={article.lastUpdated.iso}>{article.lastUpdated.label}</time>
          </p>
        )}
      </header>
      <div className="article-columns">
        <nav className="article-toc" aria-label="On this page">
          <p>On this page</p>
          <ul>
            {article.sections.map((section) => (
              <li key={section.id}>
                <a href={`#${section.id}`}>{section.title}</a>
              </li>
            ))}
          </ul>
        </nav>
        <article className="article-body" aria-label={article.title}>
          {article.notice && (
            <aside className="article-note">
              <p>{article.notice}</p>
            </aside>
          )}
          {article.sections.map((section) => (
            <section
              className="article-section"
              id={section.id}
              key={section.id}
              aria-labelledby={`${section.id}-title`}
            >
              <h2 id={`${section.id}-title`}>{section.title}</h2>
              {section.paragraphs?.map((paragraph, index) => (
                <p key={index}>
                  <InlineText text={paragraph} />
                </p>
              ))}
              {section.steps && (
                <ol>
                  {section.steps.map((step, index) => (
                    <li key={index}>
                      <InlineText text={step} />
                    </li>
                  ))}
                </ol>
              )}
              {section.items && (
                <ul>
                  {section.items.map((item, index) => (
                    <li key={index}>
                      <InlineText text={item} />
                    </li>
                  ))}
                </ul>
              )}
              {section.code && (
                <pre>
                  <code>{section.code}</code>
                </pre>
              )}
              {section.links && (
                <div className="article-links">
                  {section.links.map((link) => {
                    const isInternalRoute = link.href.startsWith("/") && !link.download;
                    if (isInternalRoute) {
                      return (
                        <Link
                          key={link.href}
                          href={link.href}
                          className="article-link-pill pressable"
                        >
                          {link.label}
                          <span aria-hidden="true"> →</span>
                        </Link>
                      );
                    }
                    return (
                      <a
                        key={link.href}
                        href={link.href}
                        className="article-link-pill pressable"
                        download={link.download || undefined}
                      >
                        {link.label}
                        <span aria-hidden="true"> {link.download ? "↓" : "→"}</span>
                      </a>
                    );
                  })}
                </div>
              )}
            </section>
          ))}
        </article>
      </div>
      {breadcrumbJsonLd && (
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(breadcrumbJsonLd) }}
        />
      )}
    </main>
  );
}
