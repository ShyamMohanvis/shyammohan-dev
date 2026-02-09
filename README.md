# Shyam Mohan Vishwakarma - Personal Portfolio

A premium, interactive personal portfolio website built with modern web technologies to showcase my projects, technical skills, and professional journey.

## 🚀 Features

- **Immersive Design:** Dark-themed, high-contrast aesthetic with ambient lighting, glassmorphism effects, and a custom "Liquid Glass" theme.
- **Scrolly-telling Experience:** Smooth scroll animations and transition effects guided by user interaction.
- **Interactive Projects Grid:** Bento-style grid layout with video previews and detailed modal views for each project.
- **Dynamic Timeline:** Visual representation of my professional career and educational background.
- **Testimonial Marquee:** Infinite scrolling marquee for certifications and achievements.
- **Responsive Layout:** Fully optimized for desktops, tablets, and mobile devices.
- **Contact Integration:** Functional contact form integrated with EmailJS.

## 🛠️ Tech Stack

- **Framework:** [Next.js 15](https://nextjs.org/) (App Router)
- **Language:** TypeScript
- **Styling:** [Tailwind CSS 3](https://tailwindcss.com/)
- **Animations:** [Framer Motion](https://www.framer.com/motion/)
- **3D Elements:** [Three.js](https://threejs.org/) & [React Three Fiber](https://docs.pmnd.rs/react-three-fiber)
- **Icons:** [Lucide React](https://lucide.dev/)
- **Deployment:** GitHub Pages

## 📂 Project Structure

```
├── src/
│   ├── app/             # Application routes (Next.js App Router)
│   ├── components/      # Reusable UI components (Hero, Projects, Skills, etc.)
│   ├── hooks/           # Custom React hooks
│   ├── lib/             # Utility functions and shared logic
│   └── styles/          # Global styles and Tailwind configuration
├── public/              # Static assets (images, videos, fonts)
├── .env.local           # Environment variables (not committed)
├── next.config.ts       # Next.js configuration
└── package.json         # Project dependencies and scripts
```

## 🏁 Getting Started

### Prerequisites

- Node.js (v18 or higher)
- npm, yarn, or pnpm

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/ShyamMohanvis/shyammohan-dev.git
   cd shyammohan-dev
   ```

2. Install dependencies:
   ```bash
   npm install
   # or
   yarn install
   ```

3. Set up environment variables:
   Create a `.env.local` file in the root directory and add the necessary variables for EmailJS:
   ```env
   NEXT_PUBLIC_EMAILJS_SERVICE_ID=your_service_id
   NEXT_PUBLIC_EMAILJS_TEMPLATE_ID=your_template_id
   NEXT_PUBLIC_EMAILJS_PUBLIC_KEY=your_public_key
   ```

4. Run the development server:
   ```bash
   npm run dev
   ```

5. Open [http://localhost:3000](http://localhost:3000) to view the portfolio.

## 📜 Scripts

- `npm run dev`: Starts the development server.
- `npm run build`: Builds the application for production (static export).
- `npm start`: Runs the built production application.
- `npm run lint`: Runs ESLint for code quality checks.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the [issues page](https://github.com/ShyamMohanvis/shyammohan-dev/issues).

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).
