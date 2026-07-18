/** @type {import('next').NextConfig} */
const nextConfig = {
  // eslint@9 + eslint-config-next@16 don't match next@14.2's built-in linter
  // ("Invalid Options: useEslintrc, extensions"). Keep lint out of the production
  // build so it can't block deploys; run `npm run lint` separately in dev/CI.
  eslint: { ignoreDuringBuilds: true },

}
module.exports = nextConfig
