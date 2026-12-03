const base = import.meta.env.BASE_URL;

export const liteUrl = `${base}lite/`;
export const creditsUrl = `${base}credits/`;
export const projectUrl = (id) => `${base}projects/${id}/`;

export function readRoute(pathname) {
  const path = pathname.slice(base.length).replace(/\/$/, '');
  if (path === 'lite') return { type: 'lite' };
  if (path === 'credits') return { type: 'credits' };
  const project = /^projects\/([a-z0-9-]+)$/.exec(path);
  return project ? { type: 'project', id: project[1] } : { type: 'home' };
}
