import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { YoutubeMoviesPage, YoutubeWatchPage } from './YoutubePages.jsx';

const apiUrl = '/api';
const jsonResponse = (data, status = 200) => ({
  ok: status >= 200 && status < 300,
  status,
  json: async () => data,
});
const renderAt = (path, element) => render(
  <MemoryRouter initialEntries={[path.replace(/\/:[^/]+/, '/abcdefghijk')]}>
    <Routes><Route path={path} element={element}/></Routes>
  </MemoryRouter>,
);

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

describe('YouTube-only movie pages', () => {
  it('shows loading skeletons while approved titles are loading', async () => {
    let finish;
    vi.stubGlobal('fetch', vi.fn(() => new Promise((resolve) => { finish = resolve; })));
    renderAt('/youtube-movies', <YoutubeMoviesPage apiUrl={apiUrl}/>);
    await waitFor(() => expect(screen.getByLabelText('Loading movies')).toBeInTheDocument());
    await waitFor(() => expect(fetch).toHaveBeenCalled());
    finish(jsonResponse([]));
    expect(await screen.findByText('No videos approved yet')).toBeInTheDocument();
  });

  it('shows the empty state when no admin-approved videos match', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(jsonResponse([])));
    renderAt('/youtube-movies', <YoutubeMoviesPage apiUrl={apiUrl}/>);
    expect(await screen.findByText('No videos approved yet')).toBeInTheDocument();
  });

  it('shows API errors instead of hiding them', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(jsonResponse({ detail: 'YouTube API key is missing.' }, 503)));
    renderAt('/youtube-movies', <YoutubeMoviesPage apiUrl={apiUrl}/>);
    expect(await screen.findByRole('alert')).toHaveTextContent('YouTube API key is missing.');
  });

  it('lists only approved YouTube metadata and links to the player', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(jsonResponse([{
      youtube_video_id: 'abcdefghijk',
      title: 'Official trailer',
      channel_title: 'Official Studio',
      published_at: '2024-12-01T00:00:00Z',
      description: 'Authorized trailer',
      thumbnail_url: 'https://img.youtube.com/vi/abcdefghijk/hqdefault.jpg',
    }])));
    renderAt('/youtube-movies', <YoutubeMoviesPage apiUrl={apiUrl}/>);
    expect(await screen.findByText('Official trailer')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Watch on Cineverse' })).toHaveAttribute('href', '/youtube-watch/abcdefghijk');
    expect(fetch).toHaveBeenCalledWith('/api/youtube/movies?query=', expect.any(Object));
  });

  it('embeds an approved video using the privacy-enhanced host', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(jsonResponse({
      video_id: 'abcdefghijk',
      title: 'Official trailer',
      channel_title: 'Official Studio',
      embeddable: true,
    })));
    renderAt('/youtube-watch/:video_id', <YoutubeWatchPage apiUrl={apiUrl}/>);
    const frame = await screen.findByTitle('Official trailer');
    expect(frame).toHaveAttribute('src', 'https://www.youtube-nocookie.com/embed/abcdefghijk');
    expect(frame).toHaveAttribute('allowfullscreen');
    expect(frame).toHaveAttribute('loading', 'lazy');
  });

  it('shows the YouTube fallback when embedding is disabled', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(jsonResponse({
      video_id: 'abcdefghijk',
      title: 'Official trailer',
      channel_title: 'Official Studio',
      embeddable: false,
    })));
    renderAt('/youtube-watch/:video_id', <YoutubeWatchPage apiUrl={apiUrl}/>);
    expect(await screen.findByText('This video cannot be embedded. Watch it on YouTube.')).toBeInTheDocument();
    expect(screen.getByRole('link', { name: 'Open on YouTube' })).toHaveAttribute('href', 'https://www.youtube.com/watch?v=abcdefghijk');
  });

  it('shows a clear unavailable state for a missing approved video', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(jsonResponse({ detail: 'This video has not been approved for Cineverse.' }, 404)));
    renderAt('/youtube-watch/:video_id', <YoutubeWatchPage apiUrl={apiUrl}/>);
    expect(await screen.findByRole('alert')).toHaveTextContent('This video has not been approved for Cineverse.');
    expect(screen.getByRole('link', { name: 'Open on YouTube' })).toHaveAttribute('href', 'https://www.youtube.com/watch?v=abcdefghijk');
  });
});
