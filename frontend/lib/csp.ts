type CspEnv = Record<string, string | undefined>;

const SELF = "'self'";
const NONE = "'none'";
const UNSAFE_INLINE = "'unsafe-inline'";

const DEFAULT_IMAGE_SOURCES = ["https://images.unsplash.com"];
const DEFAULT_STYLE_SOURCES = ["https://fonts.googleapis.com"];
const DEFAULT_FONT_SOURCES = ["https://fonts.gstatic.com"];

type CspDirective = {
  name: string;
  sources?: string[];
};

export function shouldApplyContentSecurityPolicy(env: CspEnv = process.env) {
  return env.NODE_ENV === "production";
}

export function buildContentSecurityPolicy(env: CspEnv = process.env) {
  const directives: CspDirective[] = [
    { name: "default-src", sources: [SELF] },
    { name: "base-uri", sources: [SELF] },
    { name: "object-src", sources: [NONE] },
    { name: "frame-ancestors", sources: [NONE] },
    { name: "frame-src", sources: [NONE] },
    { name: "form-action", sources: [SELF] },
    { name: "script-src", sources: [SELF, UNSAFE_INLINE] },
    {
      name: "style-src",
      sources: [SELF, UNSAFE_INLINE, ...DEFAULT_STYLE_SOURCES, ...parseCspSourceList(env.CSP_STYLE_SRC)],
    },
    {
      name: "img-src",
      sources: [
        SELF,
        "data:",
        "blob:",
        ...DEFAULT_IMAGE_SOURCES,
        ...parseCspSourceList(env.CSP_IMAGE_SRC),
      ],
    },
    {
      name: "font-src",
      sources: [SELF, "data:", ...DEFAULT_FONT_SOURCES, ...parseCspSourceList(env.CSP_FONT_SRC)],
    },
    {
      name: "media-src",
      sources: [SELF, "data:", "blob:", ...parseCspSourceList(env.CSP_MEDIA_SRC)],
    },
    {
      name: "connect-src",
      sources: [SELF, ...parseCspSourceList(env.CSP_CONNECT_SRC)],
    },
    { name: "worker-src", sources: [SELF, "blob:"] },
    { name: "manifest-src", sources: [SELF] },
  ];

  if (shouldUpgradeInsecureRequests(env)) {
    directives.push({ name: "upgrade-insecure-requests" });
  }

  return directives
    .map((directive) => {
      const sources = uniqueSources(directive.sources || []);
      return sources.length ? `${directive.name} ${sources.join(" ")}` : directive.name;
    })
    .join("; ");
}

export function parseCspSourceList(value: string | undefined) {
  if (!value?.trim()) {
    return [];
  }

  return value
    .split(/[\s,]+/)
    .map((source) => normalizeCspSource(source))
    .filter((source) => source.length > 0);
}

function normalizeCspSource(value: string) {
  const source = value.trim();
  const lowerSource = source.toLowerCase();

  if (!source) {
    return "";
  }

  if (source.includes("*")) {
    throw new Error(`CSP source wildcards are not allowed: ${source}`);
  }

  if (lowerSource === "'unsafe-eval'" || lowerSource === "unsafe-eval") {
    throw new Error("Production CSP must not allow unsafe-eval.");
  }

  if (lowerSource === "'unsafe-inline'" || lowerSource === "unsafe-inline") {
    throw new Error("Configure inline allowances in code with an explicit justification.");
  }

  if (lowerSource === SELF || lowerSource === "self") {
    return SELF;
  }

  if (lowerSource === "data:" || lowerSource === "blob:") {
    return lowerSource;
  }

  try {
    const parsed = new URL(source);
    if (parsed.protocol !== "https:" && parsed.protocol !== "http:") {
      throw new Error("Only HTTP(S) CSP origins are supported.");
    }
    return parsed.origin;
  } catch (error) {
    if (error instanceof Error && error.message === "Only HTTP(S) CSP origins are supported.") {
      throw error;
    }
    throw new Error(`Invalid CSP source origin: ${source}`);
  }
}

function uniqueSources(sources: string[]) {
  return Array.from(new Set(sources));
}

function shouldUpgradeInsecureRequests(env: CspEnv) {
  const publicSiteUrl = env.NEXT_PUBLIC_SITE_URL?.trim();
  if (!publicSiteUrl) {
    return false;
  }

  try {
    return new URL(publicSiteUrl).protocol === "https:";
  } catch {
    return false;
  }
}
