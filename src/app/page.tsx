import Hero from "@/components/Hero";
import Projects from "@/components/Projects";
import Skills from "@/components/Skills";
import Timeline from "@/components/Timeline";
import Dock from "@/components/Dock";
import Contact from "@/components/Contact";
import Achievements from "@/components/Testimonials";
import Certifications from "@/components/Blog";

export default function Home() {
  return (
    <main className="min-h-screen text-white">
      <Hero />
      <Projects />
      <Achievements />
      <Certifications />
      <Skills />
      <Timeline />
      <Dock />
      <Contact />
    </main>
  );
}
