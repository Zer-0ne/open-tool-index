import type {Metadata} from 'next';
import type {ReactNode} from 'react';
import './globals.css';
import SiteHeader from '../components/SiteHeader';
import SiteFooter from '../components/SiteFooter';
import PageEnhancements from '../components/PageEnhancements';
import {SITE_URL,assetHref} from '../lib/catalog';

export const metadata:Metadata = {
  metadataBase:new URL(SITE_URL+'/'),
  title:{default:'Open Tool Index — The open directory for software and agents',template:'%s | Open Tool Index'},
  description:'Discover developer tools, AI agents, open-source software, MCP servers, APIs, SaaS and indie products in a community-maintained directory.',
  referrer:'no-referrer',
  applicationName:'Open Tool Index',
  robots:{index:true,follow:true},
  alternates:{canonical:SITE_URL+'/',types:{'application/json':assetHref('/catalog.json'),'text/plain':assetHref('/llms.txt')}},
  openGraph:{type:'website',siteName:'Open Tool Index',locale:'en_US'}
};
export default function RootLayout({children}:{children:ReactNode}) {
 return <html lang="en"><body id="top"><PageEnhancements/><a href="#main" className="skip-link">Skip to main content</a><SiteHeader/><main id="main" className="shell">{children}</main><SiteFooter/></body></html>;
}
