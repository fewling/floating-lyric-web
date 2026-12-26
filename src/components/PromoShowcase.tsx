"use client";

import { useEffect, useRef, useState, useSyncExternalStore, type KeyboardEvent } from "react";
import Image from "next/image";
import Link from "next/link";
import { promoFilms, type PromoFilm } from "@/content/films";
import { useLyricsDemo } from "@/components/LyricsDemo";
import { Arrow } from "@/components/SiteChrome";

function subscribeReducedMotion(callback: () => void) {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
    return () => {};
  }
  const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
  mq.addEventListener("change", callback);
  return () => mq.removeEventListener("change", callback);
}

function getReducedMotionSnapshot() {
  if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
    return false;
  }
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

export function PromoShowcase() {
  const demo = useLyricsDemo();
  const sectionRef = useRef<HTMLElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const reelButtonsRef = useRef<(HTMLButtonElement | null)[]>([]);
  const [activeId, setActiveId] = useState<string>(promoFilms[0].id);
  const [engaged, setEngaged] = useState(false);
  const [ended, setEnded] = useState(false);
  const [playbackError, setPlaybackError] = useState(false);
  const [muted, setMuted] = useState(false);
  const [inView, setInView] = useState(false);

  const reducedMotion = useSyncExternalStore(
    subscribeReducedMotion,
    getReducedMotionSnapshot,
    () => false,
  );

  const activeIndex = Math.max(
    0,
    promoFilms.findIndex((film) => film.id === activeId),
  );
  const activeFilm: PromoFilm = promoFilms[activeIndex] ?? promoFilms[0];
  const nextFilm: PromoFilm = promoFilms[(activeIndex + 1) % promoFilms.length];
  const prevFilm: PromoFilm = promoFilms[(activeIndex - 1 + promoFilms.length) % promoFilms.length];

  useEffect(() => {
    const node = sectionRef.current;
    if (!node || typeof IntersectionObserver === "undefined") return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries.some((entry) => entry.isIntersecting)) {
          setInView(true);
          observer.disconnect();
        }
      },
      { rootMargin: "200px 0px" },
    );
    observer.observe(node);
    return () => observer.disconnect();
  }, []);

  function selectFilm(id: string) {
    if (id === activeId) return;
    const video = videoRef.current;
    if (video) {
      video.pause();
      video.removeAttribute("src");
      video.load();
    }
    setEngaged(false);
    setEnded(false);
    setPlaybackError(false);
    setActiveId(id);
  }

  function startPlayback() {
    demo?.pause();
    demo?.minimize();
    setInView(true);
    setEngaged(true);
    setEnded(false);
    setPlaybackError(false);
    const video = videoRef.current;
    if (!video) return;
    if (video.getAttribute("src") !== activeFilm.videoSrc || playbackError || video.error != null) {
      video.setAttribute("src", activeFilm.videoSrc);
      video.load();
    }
    if (video.ended) {
      video.currentTime = 0;
    }
    video.muted = muted;
    const result = video.play();
    if (result && typeof result.catch === "function") {
      result.catch(() => {
        // Native controls remain visible if playback is blocked by browser policy.
      });
    }
  }

  function toggleMute() {
    const nextMuted = !muted;
    setMuted(nextMuted);
    if (videoRef.current) {
      videoRef.current.muted = nextMuted;
    }
  }

  function handleReelKeyDown(event: KeyboardEvent<HTMLButtonElement>, index: number) {
    let targetIndex: number | null = null;
    if (event.key === "ArrowRight" || event.key === "ArrowDown") {
      targetIndex = (index + 1) % promoFilms.length;
    } else if (event.key === "ArrowLeft" || event.key === "ArrowUp") {
      targetIndex = (index - 1 + promoFilms.length) % promoFilms.length;
    } else if (event.key === "Home") {
      targetIndex = 0;
    } else if (event.key === "End") {
      targetIndex = promoFilms.length - 1;
    }
    if (targetIndex === null) return;
    event.preventDefault();
    selectFilm(promoFilms[targetIndex].id);
    reelButtonsRef.current[targetIndex]?.focus();
  }

  const videoSrc = inView || engaged ? activeFilm.videoSrc : undefined;

  return (
    <section
      ref={sectionRef}
      id="films"
      className="promo-section section-wrap"
      aria-labelledby="promo-heading"
    >
      <div className="promo-header">
        <div>
          <p className="eyebrow">Cinetic Studio films</p>
          <h2 id="promo-heading">See every part of the app in motion.</h2>
        </div>
        <p className="promo-lead">
          Six short, mute-readable product films covering the floating overlay, instant sync,
          built-in AI translation &amp; romanization, GPU fluid Lyric Stage, local Lyrics Hub, and
          Curated Overlay Themes.
        </p>
      </div>

      <div className="promo-stage-card">
        <div
          className="promo-viewport"
          data-engaged={engaged || undefined}
          data-ended={ended || undefined}
        >
          <video
            key={activeFilm.id}
            ref={videoRef}
            className="promo-video"
            width={1280}
            height={720}
            src={videoSrc}
            poster={activeFilm.posterSrc}
            preload="none"
            playsInline
            muted={muted}
            controls={engaged && !ended && !playbackError}
            aria-label={`${activeFilm.title} (${activeFilm.duration})`}
            onPlay={() => {
              demo?.pause();
              demo?.minimize();
              setEngaged(true);
              setEnded(false);
              setPlaybackError(false);
            }}
            onEnded={() => {
              setEnded(true);
            }}
            onError={() => {
              if (engaged) setPlaybackError(true);
            }}
          />
          {!engaged && (
            <div className="promo-poster-overlay">
              <div className="promo-poster-dock">
                <button
                  type="button"
                  className="promo-play-button pressable"
                  onClick={startPlayback}
                  aria-label={`Play ${activeFilm.title} (${activeFilm.duration})`}
                >
                  <span className="promo-play-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="currentColor">
                      <path d="M8 5.5v13l11-6.5-11-6.5Z" />
                    </svg>
                  </span>
                  <span className="promo-play-text">
                    Play film
                    <span className="promo-play-duration">{activeFilm.duration}</span>
                  </span>
                </button>
                {reducedMotion && (
                  <p className="promo-motion-note">
                    Reduced motion is on — showing static poster until you press Play.
                  </p>
                )}
              </div>
            </div>
          )}
          {engaged && ended && !playbackError && (
            <div className="promo-poster-overlay promo-ended-overlay">
              <div className="promo-ended-actions">
                <button
                  type="button"
                  className="promo-play-button pressable"
                  onClick={startPlayback}
                  aria-label={`Replay ${activeFilm.title}`}
                >
                  <span className="promo-play-icon" aria-hidden="true">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2">
                      <path
                        d="M3 12a9 9 0 1 0 3-6.7L3 8m0-5v5h5"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                      />
                    </svg>
                  </span>
                  <span className="promo-play-text">Replay film</span>
                </button>
                <button
                  type="button"
                  className="promo-next-button pressable"
                  onClick={() => selectFilm(nextFilm.id)}
                >
                  Next: {nextFilm.indexLabel} {nextFilm.shortTitle}
                  <Arrow />
                </button>
              </div>
            </div>
          )}
          {playbackError && (
            <div className="promo-poster-overlay promo-ended-overlay" role="alert">
              <div className="promo-ended-actions">
                <p className="promo-motion-note">
                  This film couldn’t load right now. Check your connection and try again.
                </p>
                <button
                  type="button"
                  className="promo-play-button pressable"
                  onClick={startPlayback}
                >
                  <span className="promo-play-text">Retry film</span>
                </button>
              </div>
            </div>
          )}
        </div>

        <div className="promo-meta">
          <div className="promo-meta-copy">
            <div className="promo-meta-top">
              <span className="promo-badge">Film {activeFilm.indexLabel} / 06</span>
              <span className="promo-duration-pill">{activeFilm.duration}</span>
              <button
                type="button"
                className="promo-mute-toggle pressable"
                aria-pressed={muted}
                onClick={toggleMute}
              >
                {muted ? "Audio muted" : "Sound on"}
              </button>
              <div className="promo-stepper" role="group" aria-label="Step between films">
                <button
                  type="button"
                  className="promo-step-button pressable"
                  onClick={() => selectFilm(prevFilm.id)}
                  aria-label={`Previous film: ${prevFilm.shortTitle}`}
                >
                  Prev
                </button>
                <button
                  type="button"
                  className="promo-step-button pressable"
                  onClick={() => selectFilm(nextFilm.id)}
                  aria-label={`Next film: ${nextFilm.shortTitle}`}
                >
                  Next
                </button>
              </div>
            </div>
            <h3>{activeFilm.title}</h3>
            <p className="promo-summary">{activeFilm.summary}</p>
            <ul className="promo-chips" aria-label="Film highlights">
              {activeFilm.highlights.map((chip) => (
                <li key={chip}>{chip}</li>
              ))}
            </ul>
          </div>
          <div className="promo-meta-action">
            <Link className="text-link" href={activeFilm.guideHref}>
              {activeFilm.guideLabel}
              <Arrow />
            </Link>
          </div>
        </div>
      </div>

      <div className="promo-reel" role="group" aria-label="Choose a product film">
        {promoFilms.map((film, index) => {
          const isSelected = film.id === activeFilm.id;
          return (
            <button
              key={film.id}
              ref={(el) => {
                reelButtonsRef.current[index] = el;
              }}
              type="button"
              className="promo-reel-card pressable"
              aria-pressed={isSelected}
              onClick={() => selectFilm(film.id)}
              onKeyDown={(event) => handleReelKeyDown(event, index)}
            >
              <span className="promo-reel-thumb">
                <Image
                  src={film.posterSrc}
                  alt={film.posterAlt}
                  width={640}
                  height={360}
                  loading="lazy"
                  decoding="async"
                />
                <span className="promo-reel-duration" aria-hidden="true">
                  {film.duration}
                </span>
              </span>
              <span className="promo-reel-body">
                <span className="promo-reel-index">{film.indexLabel}</span>
                <span className="promo-reel-title">{film.shortTitle}</span>
              </span>
            </button>
          );
        })}
      </div>
    </section>
  );
}
