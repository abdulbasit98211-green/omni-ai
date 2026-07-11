import { DefaultSession } from 'next-auth'

declare module 'next-auth' {
  interface Session {
    /** HS256 JWT signed with NEXTAUTH_SECRET — sent as Authorization: Bearer to FastAPI. */
    backendToken: string
    user: {
      id: string
    } & DefaultSession['user']
  }

  interface User {
    id: string
    email: string
  }
}

declare module 'next-auth/jwt' {
  interface JWT {
    id: string
    backendToken: string
  }
}
