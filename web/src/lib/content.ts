import { z } from 'zod';
import profileRaw from '../../../content/profile.json';
import publicationsRaw from '../../../content/publications.json';
import projectsRaw from '../../../content/projects.json';
import dispatchesRaw from '../../../content/research_dispatches.json';
import telemetryRaw from '../../../content/daily_product_telemetry.json';
import consultingRaw from '../../../content/consulting.json';
import labRaw from '../../../content/periastra_lab.json';

export const ProfileSchema = z.object({
  name: z.string(),
  email: z.string().email(),
  lede: z.string(),
  bio: z.array(z.string()),
  links: z.array(z.object({ label: z.string(), href: z.string().url() })),
  education: z.array(
    z.object({
      degree: z.string(),
      place: z.string(),
      dates: z.string(),
      detail: z.string().optional(),
    })
  ),
  appointments: z.array(
    z.object({
      role: z.string(),
      org: z.string(),
      place: z.string(),
      dates: z.string(),
      text: z.string(),
      project: z.string().optional(),
    })
  ),
  engineering: z
    .array(
      z.object({
        role: z.string(),
        org: z.string(),
        place: z.string(),
        dates: z.string(),
        text: z.string(),
        project: z.string().optional(),
      })
    )
    .default([]),
});

export const PublicationSchema = z.object({
  id: z.string(),
  title: z.string(),
  authors: z.array(z.string()),
  venue: z.string().optional(),
  volume: z.string().optional(),
  pages: z.string().optional(),
  year: z.union([z.string(), z.number()]).transform(String),
  doi: z.string().optional(),
  arxiv: z.string().optional(),
  selected: z.boolean().optional(),
  project: z.string().optional(),
  note: z.string().optional(),
});

export const PublicationsFileSchema = z.object({
  articles: z.array(PublicationSchema).default([]),
  preprints: z.array(PublicationSchema).default([]),
  proceedings: z.array(PublicationSchema).default([]),
});

export const ProjectSchema = z.object({
  slug: z.string(),
  href: z.string().nullish(),
  field: z.string(),
  kind: z.string().nullish(),
  title: z.string(),
  headline: z.string().nullish(),
  question: z.string().nullish(),
  summary: z.string(),
  approach: z.array(z.string()).nullish(),
  results: z.array(z.tuple([z.string(), z.string()])).nullish(),
  tools: z.string().nullish(),
  period: z.string().nullish(),
  institution: z.string().nullish(),
  location: z.string().nullish(),
  role: z.string().nullish(),
  repo: z.string().nullish(),
  featured: z.number().nullish(),
});

export const ProjectsFileSchema = z.object({
  fields: z.array(z.object({ id: z.string(), title: z.string(), intro: z.string() })),
  projects: z.array(ProjectSchema),
});

export const ResearchDispatchSchema = z.object({
  slug: z.string(),
  date: z.string(),
  track_id: z.string(),
  track_label: z.string(),
  title: z.string(),
  dek: z.string(),
  arxiv_id: z.string(),
  arxiv_url: z.string().url(),
  paper_title: z.string(),
  paper_authors: z.string(),
  paper_published: z.string().optional(),
  problem: z.string(),
  analysis: z.string(),
  verification_engine: z.string(),
  verification_metric: z.string(),
  verification_summary: z.string(),
  receipt_sha256: z.string(),
  assumptions_and_limits: z.string(),
  product_href: z.string().optional(),
  product_label: z.string().optional(),
  workbench_href: z.string().optional(),
  workbench_label: z.string().optional(),
});

export const ResearchDispatchesFileSchema = z.object({
  updated_utc: z.string(),
  dispatches: z.array(ResearchDispatchSchema),
});

export const TelemetryEngineSchema = z.object({
  status: z.string(),
  version: z.string(),
  summary_metric: z.string(),
  receipt_sha256: z.string(),
});

export const DailyTelemetrySchema = z.object({
  updated_utc: z.string(),
  date: z.string(),
  engines: z.record(z.string(), TelemetryEngineSchema),
  overall_receipt_sha256: z.string(),
  pypi_packages: z
    .array(
      z.object({
        package: z.string(),
        local_version: z.string(),
        pypi_version: z.string().nullable(),
        status: z.string(),
      })
    )
    .default([]),
});

export const ConsultingSchema = z.object({
  title: z.string(),
  lede: z.string(),
  services: z.array(
    z.object({
      id: z.string(),
      title: z.string(),
      short: z.string(),
      text: z.string(),
      tools: z.string(),
      problems: z.array(z.string()).default([]),
      deliverables: z.array(z.string()).default([]),
      proof: z.array(z.tuple([z.string(), z.string()])).default([]),
    })
  ),
});

export const LabPortalSchema = z.object({
  id: z.string(),
  wide: z.boolean().optional(),
  tag: z.string(),
  title: z.string(),
  summary: z.string(),
  specs: z.array(z.tuple([z.string(), z.string()])).default([]),
  cta: z.string(),
  href: z.string(),
});

export const PeriastraLabSchema = z.object({
  brand: z.string(),
  descriptor: z.string(),
  portals: z.array(LabPortalSchema),
});

export type ProfileData = z.infer<typeof ProfileSchema>;
export type Publication = z.infer<typeof PublicationSchema>;
export type ProjectItem = z.infer<typeof ProjectSchema>;
export type ResearchDispatch = z.infer<typeof ResearchDispatchSchema>;
export type DailyTelemetry = z.infer<typeof DailyTelemetrySchema>;
export type ConsultingData = z.infer<typeof ConsultingSchema>;
export type PeriastraLabData = z.infer<typeof PeriastraLabSchema>;

export function loadProfile(): ProfileData {
  return ProfileSchema.parse(profileRaw);
}

export function loadPublications() {
  return PublicationsFileSchema.parse(publicationsRaw);
}

export function loadProjects() {
  return ProjectsFileSchema.parse(projectsRaw);
}

export function loadResearchDispatches() {
  return ResearchDispatchesFileSchema.parse(dispatchesRaw);
}

export function loadDailyTelemetry(): DailyTelemetry {
  return DailyTelemetrySchema.parse(telemetryRaw);
}

export function loadConsulting(): ConsultingData {
  return ConsultingSchema.parse(consultingRaw);
}

export function loadPeriastraLab(): PeriastraLabData {
  const raw = PeriastraLabSchema.parse(labRaw);
  const telemetry = loadDailyTelemetry();
  const coolopsVer = `v${telemetry.engines['periastra-coolops']?.version ?? '1.1.0'}`;
  return {
    ...raw,
    portals: raw.portals.map((p) => ({
      ...p,
      title: p.title.replace('{COOLOPS_VER}', coolopsVer),
      href: p.href.replace(/\.html$/, ''),
    })),
  };
}

export function normalizeLegacyHref(href?: string): string {
  if (!href) return '/';
  if (href.startsWith('http://') || href.startsWith('https://') || href.startsWith('mailto:')) {
    return href;
  }
  const clean = href.replace(/^\.\//, '').replace(/\.html$/, '');
  return clean.startsWith('/') ? clean : `/${clean}`;
}
