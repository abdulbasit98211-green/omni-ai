import { NextAuthOptions } from 'next-auth';
import CredentialsProvider from 'next-auth/providers/credentials';
import { SignJWT } from 'jose';

const secretKey = process.env.NEXTAUTH_SECRET || 'default-fallback-secret-key-32-chars-long-or-more';
const jwtSecret = new TextEncoder().encode(secretKey);
const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const authOptions: NextAuthOptions = {
  secret: secretKey,
  providers: [
    CredentialsProvider({
      name: 'Credentials',
      credentials: {
        email: { label: 'Email', type: 'email', placeholder: 'you@example.com' },
        password: { label: 'Password', type: 'password' },
      },
      async authorize(credentials) {
        if (!credentials?.email || !credentials?.password) return null;

        try {
          const res = await fetch(`${API_URL}/api/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
              email: credentials.email,
              password: credentials.password,
            }),
          });

          if (!res.ok) return null;

          const user = await res.json();
          return { id: user.id, email: user.email, name: user.email };
        } catch {
          return null;
        }
      },
    }),
  ],

  session: { strategy: 'jwt' },
  pages: { signIn: '/login' },

  callbacks: {
    async jwt({ token, user }) {
      // On initial sign-in: attach user id and mint a backend-verifiable HS256 JWT.
      if (user) {
        token.id = user.id;
        token.backendToken = await new SignJWT({ sub: user.id, email: user.email })
          .setProtectedHeader({ alg: 'HS256' })
          .setIssuedAt()
          .setExpirationTime('24h')
          .sign(jwtSecret);
      }
      return token;
    },
    async session({ session, token }) {
      if (session.user) {
        session.user.id = token.id;
        session.backendToken = token.backendToken;
      }
      return session;
    },
  },
};
