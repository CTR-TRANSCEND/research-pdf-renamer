// Tailwind 2.2.19 build config for the self-hosted, purged stylesheet
// (frontend/static/css/tailwind.min.css). Same defaults as the former CDN
// build; only classes found in the templates and JS are kept.
// Rebuild after adding Tailwind classes:
//   cd frontend && NODE_ENV=production npx -y -p tailwindcss@2.2.19 -p postcss@8 -p autoprefixer@10 \
//     tailwindcss -c tailwind.config.js -o static/css/tailwind.min.css --minify
module.exports = {
  purge: {
    enabled: true,
    content: ['./templates/**/*.html', './static/js/**/*.js'],
  },
  theme: { extend: {} },
  variants: { extend: {} },
  plugins: [],
};
