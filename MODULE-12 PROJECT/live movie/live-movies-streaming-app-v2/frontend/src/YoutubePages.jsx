import React from 'react';
import { Link, useParams } from 'react-router-dom';

const apiJson = async (url, options) => {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || `Request failed (${response.status})`);
  return data;
};

function PageHeader() {
  return <header className="topbar catalog-topbar">
    <Link to="/" className="brand"><span className="brand-mark">▶</span><span>cine<span>verse</span></span></Link>
    <nav><Link to="/">Home</Link><Link to="/youtube-movies">YouTube Movies</Link><Link to="/watchlist">My List</Link></nav>
  </header>;
}

function formatYear(date) {
  return date ? date.slice(0, 4) : 'Year unavailable';
}

function MovieCard({ movie }) {
  return <article className="youtube-movie-card">
    <div className="youtube-poster">
      <img src={movie.thumbnail_url} alt={`${movie.title} YouTube thumbnail`} loading="lazy"/>
      <span className="youtube-approved-badge">ADMIN APPROVED</span>
    </div>
    <div className="youtube-movie-copy">
      <h2>{movie.title}</h2>
      <div className="youtube-movie-meta"><span>{formatYear(movie.published_at)}</span><span>{movie.channel_title}</span></div>
      <p>{movie.description || 'No description provided.'}</p>
      <Link className="primary" to={`/youtube-watch/${movie.youtube_video_id}`}>Watch on Cineverse</Link>
    </div>
  </article>;
}

export function YoutubeMoviesPage({ apiUrl }) {
  const [query, setQuery] = React.useState('');
  const [movies, setMovies] = React.useState([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState('');
  const [refresh, setRefresh] = React.useState(0);

  React.useEffect(() => {
    let active = true;
    const controller = new AbortController();
    const timer = setTimeout(async () => {
      setLoading(true);
      setError('');
      try {
        const data = await apiJson(
          `${apiUrl}/youtube/movies?query=${encodeURIComponent(query.trim())}`,
          { signal: controller.signal },
        );
        if (active) setMovies(data);
      } catch (requestError) {
        if (active && requestError.name !== 'AbortError') {
          setMovies([]);
          setError(requestError.message || 'Could not load approved YouTube videos.');
        }
      } finally {
        if (active) setLoading(false);
      }
    }, 200);
    return () => {
      active = false;
      clearTimeout(timer);
      controller.abort();
    };
  }, [apiUrl, query, refresh]);

  return <><PageHeader/><main className="catalog-page">
    <div className="eyebrow">ADMIN-APPROVED VIDEO CATALOG</div>
    <div className="catalog-heading">
      <div><h1>YouTube Movies</h1><p>Only videos reviewed and approved by an administrator are listed. Catalog details come from YouTube.</p></div>
      <form className="catalog-search" onSubmit={(event) => { event.preventDefault(); setQuery(event.currentTarget.elements.movieQuery.value); }}>
        <input name="movieQuery" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search approved movies..." aria-label="Search approved movies"/>
        <button className="primary" type="submit">Search</button>
      </form>
    </div>
    {loading && <div className="youtube-movie-grid" aria-label="Loading movies">{[1, 2, 3, 4, 5, 6].map((item) => <div className="youtube-movie-skeleton" key={item}/>)}</div>}
    {!loading && error && <div className="catalog-state error-state" role="alert"><h2>Could not load videos</h2><p>{error}</p><button className="secondary" onClick={() => setRefresh((current) => current + 1)}>Try again</button></div>}
    {!loading && !error && !movies.length && <div className="catalog-state"><h2>{query ? 'No approved videos found' : 'No videos approved yet'}</h2><p>{query ? 'Try another title or channel name.' : 'An administrator must approve an authorized, embeddable YouTube video before it appears here.'}</p></div>}
    {!loading && !error && movies.length > 0 && <div className="youtube-movie-grid">{movies.map((movie) => <MovieCard key={movie.youtube_video_id} movie={movie}/>)}</div>}
  </main></>;
}

export function YoutubeWatchPage({ apiUrl }) {
  const { video_id: videoId } = useParams();
  const [video, setVideo] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState('');
  const [embedFailed, setEmbedFailed] = React.useState(false);
  const youtubeUrl = `https://www.youtube.com/watch?v=${encodeURIComponent(videoId)}`;

  React.useEffect(() => {
    let active = true;
    setLoading(true);
    setError('');
    setEmbedFailed(false);
    apiJson(`${apiUrl}/youtube/video/${encodeURIComponent(videoId)}`)
      .then((data) => { if (active) setVideo(data); })
      .catch((requestError) => { if (active) setError(requestError.message || 'Could not verify this YouTube video.'); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [apiUrl, videoId]);

  return <><PageHeader/><main className="catalog-page youtube-watch-page">
    <Link to="/youtube-movies" className="back">← YouTube Movies</Link>
    {loading && <div className="youtube-player-skeleton" aria-label="Loading video"/>}
    {!loading && error && <div className="catalog-state error-state" role="alert">
      <h1>Video unavailable</h1><p>{error}</p><a className="secondary" href={youtubeUrl} target="_blank" rel="noreferrer">Open on YouTube</a>
    </div>}
    {!loading && !error && video && <>
      <div className="eyebrow">ADMIN-APPROVED YOUTUBE SOURCE</div><h1>{video.title}</h1>
      <p className="live-note">{video.channel_title} · {formatYear(video.published_at)}</p>
      {video.embeddable && !embedFailed
        ? <div className="youtube-player"><iframe src={`https://www.youtube-nocookie.com/embed/${encodeURIComponent(videoId)}`} title={video.title} loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowFullScreen onError={() => setEmbedFailed(true)}/></div>
        : <div className="unavailable-notice"><strong>This video cannot be embedded. Watch it on YouTube.</strong><span>The video owner or YouTube does not currently allow playback inside this website.</span></div>}
      <a className="secondary open-youtube" href={youtubeUrl} target="_blank" rel="noreferrer">Open on YouTube</a>
    </>}
  </main></>;
}

export function AdminYoutubePage({ apiUrl }) {
  const token = localStorage.getItem('cineverse_token');
  const headers = { Authorization: `Bearer ${token}` };
  const [query, setQuery] = React.useState('');
  const [candidates, setCandidates] = React.useState([]);
  const [approvals, setApprovals] = React.useState([]);
  const [selectedVideo, setSelectedVideo] = React.useState(null);
  const [confirmed, setConfirmed] = React.useState(false);
  const [busy, setBusy] = React.useState(false);
  const [error, setError] = React.useState('');
  const [message, setMessage] = React.useState('');

  const loadApprovals = React.useCallback(async () => {
    try { setApprovals(await apiJson(`${apiUrl}/admin/youtube/approvals`, { headers })); }
    catch (requestError) { setError(requestError.message); }
  }, [apiUrl, token]);
  React.useEffect(() => { loadApprovals(); }, [loadApprovals]);

  const searchYoutube = async (event) => {
    event.preventDefault();
    setBusy(true); setError('');
    try {
      const data = await apiJson(`${apiUrl}/admin/youtube/search?query=${encodeURIComponent(query)}`, { headers });
      setCandidates(data.results || []);
    } catch (requestError) { setError(requestError.message); }
    finally { setBusy(false); }
  };
  const previewYoutube = async (candidate) => {
    setBusy(true); setError(''); setSelectedVideo(null); setConfirmed(false);
    try {
      setSelectedVideo(await apiJson(`${apiUrl}/admin/youtube/video/${candidate.video_id}`, { headers }));
    } catch (requestError) { setError(requestError.message); }
    finally { setBusy(false); }
  };
  const approve = async () => {
    if (!selectedVideo || !confirmed) return;
    setBusy(true); setError(''); setMessage('');
    try {
      await apiJson(`${apiUrl}/admin/youtube/approve`, {
        method: 'POST',
        headers: { ...headers, 'Content-Type': 'application/json' },
        body: JSON.stringify({ video_id: selectedVideo.video_id, confirm_authorized: true }),
      });
      setMessage('YouTube video approved and added to the catalog.');
      setSelectedVideo(null); setConfirmed(false);
      await loadApprovals();
    } catch (requestError) { setError(requestError.message); }
    finally { setBusy(false); }
  };
  const removeApproval = async (videoId) => {
    setBusy(true); setError(''); setMessage('');
    try {
      await apiJson(`${apiUrl}/admin/youtube/approve/${videoId}`, { method: 'DELETE', headers });
      setMessage('Approved video removed.');
      await loadApprovals();
    } catch (requestError) { setError(requestError.message); }
    finally { setBusy(false); }
  };

  return <><PageHeader/><main className="catalog-page admin-youtube-page">
    <div className="eyebrow">ADMIN CONSOLE</div><h1>YouTube source approval</h1>
    <p className="live-note">Only approve videos you have independently verified as authorized by the studio, distributor, or rights holder. Embeddable does not mean licensed.</p>
    {error && <div className="catalog-state error-state" role="alert">{error}</div>}
    {message && <div className="catalog-state success-state" role="status">{message}</div>}
    <section className="youtube-admin-panel"><h2>Find and review YouTube videos</h2>
      <form className="catalog-search" onSubmit={searchYoutube}><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search official title or channel..." aria-label="Search YouTube videos"/><button className="primary" disabled={busy}>Search</button></form>
      <div className="admin-candidates">{candidates.map((candidate) => <button type="button" className={selectedVideo?.video_id === candidate.video_id ? 'candidate selected' : 'candidate'} key={candidate.video_id} disabled={busy} onClick={() => previewYoutube(candidate)}>
        <img src={candidate.thumbnail_url} alt="" loading="lazy"/><span><strong>{candidate.title}</strong><small>{candidate.channel_title} · Select to verify embed status</small></span>
      </button>)}</div>
      {selectedVideo && <div className="selected-source"><strong>{selectedVideo.title}</strong><p>Channel: {selectedVideo.channel_title}. Embeddable: {selectedVideo.embeddable ? 'Yes' : 'No'} · Visibility: {selectedVideo.privacy_status || 'unknown'}. Confirm rights ownership before approving.</p>
        <label className="authorization-confirm"><input type="checkbox" checked={confirmed} onChange={(event) => setConfirmed(event.target.checked)}/> I verified this is an official, authorized video and have permission to embed it.</label>
        <button className="primary" disabled={busy || !confirmed || selectedVideo.embeddable !== true || selectedVideo.privacy_status !== 'public'} onClick={approve}>Approve video</button>
      </div>}
    </section>
    <section className="youtube-admin-panel approvals-panel"><h2>Approved videos</h2>{approvals.length ? approvals.map((approval) => <div className="approval-row" key={approval.youtube_video_id}><span><strong>{approval.title}</strong><small>{approval.channel_title} · {approval.youtube_video_id}</small></span><button className="secondary" disabled={busy} onClick={() => removeApproval(approval.youtube_video_id)}>Remove</button></div>) : <p>No approved YouTube sources.</p>}</section>
  </main></>;
}
