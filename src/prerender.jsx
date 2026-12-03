import { renderToStaticMarkup } from 'react-dom/server';
import { PROJECTS } from './data/content';
import Credits from './ui/Credits';
import StaticSite from './ui/StaticSite';

export function renderPages({ title, description }) {
  return [
    { path: '', title, description, markup: renderToStaticMarkup(<StaticSite />) },
    { path: 'lite/', title: 'Lite portfolio · Shyam Mohan Vishwakarma', description, markup: renderToStaticMarkup(<StaticSite reason="chosen" />) },
    { path: 'credits/', title: 'Asset credits · Shyam Mohan Vishwakarma', description: 'Sources and licenses for the models, images, and typography used in this portfolio.', markup: renderToStaticMarkup(<Credits />) },
    ...PROJECTS.map((project) => ({
      path: `projects/${project.id}/`,
      title: `${project.name} · Shyam Mohan Vishwakarma`,
      description: project.oneLiner,
      markup: renderToStaticMarkup(<StaticSite projectId={project.id} />),
    })),
  ];
}
