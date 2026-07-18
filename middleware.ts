export { default } from 'next-auth/middleware';

export const config = {
  // Only protect specific authenticated routes; home page (/) is public for guest mode.
  matcher: ['/settings', '/profile', '/history'],
};
