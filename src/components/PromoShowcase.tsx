"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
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
  const [activeId, setActiveId] = useState<string>(promoFilms[0].id);
  const [engaged, setEngaged] = useState(false);
  const [muted, setMuted] = useState(false);
  const [inView, setInView] = useState(false);

  const reducedMotion = useSyncExternalStore(
    subscribeReducedMotion,
    getReducedMotionSnapshot,
    () => false,
  );

  const activeFilm: PromoFilm = promoFilms.find((film) => film.id === activeId) ?? promoFilms[0];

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
    setActiveId(id);
  }

  function startPlayback() {
    demo?.pause();
    setInView(true);
    setEngaged(true);
    const video = videoRef.current;
    if (!video) return;
    if (video.getAttribute("src") !== activeFilm.videoSrc) {
      video.setAttribute("src", activeFilm.videoSrc);
      video.load();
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
          built-in AI translation, fullscreen Lyric Stage, local Lyrics Hub, and Window Configs.
        </p>
      </div>

      <div className="promo-stage-card">
        <div className="promo-viewport" data-engaged={engaged || undefined}>
          <video
            key={activeFilm.id}
            ref={videoRef}
            className="promo-video"
            src={videoSrc}
            poster={activeFilm.posterSrc}
            preload="none"
            playsInline
            muted={muted}
            controls={engaged}
            aria-label={`${activeFilm.title} (${activeFilm.duration})`}
            onPlay={() => {
              demo?.pause();
              setEngaged(true);
            }}
          />
          {!engaged && (
            <div className="promo-poster-overlay">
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
          )}
        </div>

        <div className="promo-meta">
          <div className="promo-meta-copy">
            <div className="promo-meta-top">
              <span className="promo-badge">Film {activeFilm.indexLabel} / 06</span>
              <span className="promo-duration-pill">{activeFilm.duration}</span>
              <button
                type="button"
                className="promo-mute-toggle"
                aria-pressed={muted}
                onClick={toggleMute}
              >
                {muted ? "Audio muted" : "Sound on"}
              </button>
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
        {promoFilms.map((film) => {
          const isSelected = film.id === activeFilm.id;
          return (
            <button
              key={film.id}
              type="button"
              className="promo-reel-card pressable"
              aria-pressed={isSelected}
              onClick={() => selectFilm(film.id)}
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
