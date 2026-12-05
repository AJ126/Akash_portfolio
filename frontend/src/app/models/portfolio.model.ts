export interface SocialLink {
  label: string;
  url: string;
}

export interface Profile {
  name: string;
  role: string;
  location: string;
  email: string;
  phone: string;
  intro: string;
  availability: string;
  social_links: SocialLink[];
}

export interface About {
  eyebrow: string;
  heading: string;
  paragraphs: string[];
}

export interface SkillGroup {
  name: string;
  items: string[];
}

export interface Project {
  name: string;
  description: string;
  tags: string[];
  url?: string;
  featured: boolean;
}

export interface Experience {
  role: string;
  company: string;
  period: string;
  description: string;
}

export interface PortfolioContent {
  profile: Profile;
  about: About;
  skills: SkillGroup[];
  projects: Project[];
  experience: Experience[];
}
