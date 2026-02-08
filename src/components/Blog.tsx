"use client";

import { motion } from "framer-motion";
import { ExternalLink, Award, Sparkles } from "lucide-react";

const CERTIFICATIONS = [
  {
    title: "Deep Learning for Developers",
    issuer: "Professional",
    date: "Sept 2025",
    link: "#",
    color: "group-hover:text-blue-400",
    bg: "group-hover:bg-blue-500/10",
    border: "group-hover:border-blue-500/30"
  },
  {
    title: "ReactJS Certification",
    issuer: "Infosys Springboard",
    date: "Aug 2025",
    link: "#",
    color: "group-hover:text-cyan-400",
    bg: "group-hover:bg-cyan-500/10",
    border: "group-hover:border-cyan-500/30"
  },
  {
    title: "Angular",
    issuer: "Infosys Springboard",
    date: "June 2025",
    link: "#",
    color: "group-hover:text-red-400",
    bg: "group-hover:bg-red-500/10",
    border: "group-hover:border-red-500/30"
  },
  {
    title: "Unix and Linux OS Fundamentals",
    issuer: "Infosys Springboard",
    date: "Mar 2025",
    link: "#",
    color: "group-hover:text-orange-400",
    bg: "group-hover:bg-orange-500/10",
    border: "group-hover:border-orange-500/30"
  },
  {
    title: "Probability and Statistics using Python",
    issuer: "Infosys Springboard",
    date: "Aug 2024",
    link: "#",
    color: "group-hover:text-purple-400",
    bg: "group-hover:bg-purple-500/10",
    border: "group-hover:border-purple-500/30"
  },
  {
    title: "Object Oriented Programming using Python",
    issuer: "Infosys Springboard",
    date: "Aug 2024",
    link: "#",
    color: "group-hover:text-yellow-400",
    bg: "group-hover:bg-yellow-500/10",
    border: "group-hover:border-yellow-500/30"
  },
  {
    title: "Programming in C",
    issuer: "Infosys Springboard",
    date: "Apr 2024",
    link: "#",
    color: "group-hover:text-green-400",
    bg: "group-hover:bg-green-500/10",
    border: "group-hover:border-green-500/30"
  }
];

export default function Certifications() {
  return (
    <section className="relative z-20 py-24 overflow-hidden" id="certifications">
      <div className="max-w-7xl mx-auto px-4 md:px-8 mb-20 text-center">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.8 }}
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/5 border border-white/10 mb-6 backdrop-blur-md">
            <Sparkles className="w-4 h-4 text-yellow-400" />
            <span className="text-xs font-bold tracking-widest text-gray-300 uppercase">Recognitions</span>
          </div>

          <h2 className="text-5xl md:text-7xl font-bold text-white mb-6">
            Certifications
          </h2>
          <p className="text-xl text-gray-400 max-w-2xl mx-auto font-light">
            Verified expertise across diverse domains
          </p>
        </motion.div>
      </div>

      {/* Infinite Scroll Container */}
      <div className="relative w-full overflow-hidden">
        {/* Gradient Mask for fading edges */}
        <div className="absolute left-0 top-0 bottom-0 w-32 md:w-64 bg-gradient-to-r from-[#030014] to-transparent z-20 pointer-events-none" />
        <div className="absolute right-0 top-0 bottom-0 w-32 md:w-64 bg-gradient-to-l from-[#030014] to-transparent z-20 pointer-events-none" />

        <div className="flex w-max animate-marquee hover:[animation-play-state:paused]">
          <div className="flex gap-8 py-8 px-4">
            {CERTIFICATIONS.map((cert, index) => (
              <CertificationCard key={index} cert={cert} />
            ))}
          </div>
          <div className="flex gap-8 py-8 px-4" aria-hidden="true">
            {CERTIFICATIONS.map((cert, index) => (
              <CertificationCard key={`dup-${index}`} cert={cert} />
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

function CertificationCard({ cert }: { cert: any }) {
  return (
    <div
      className={`
        group relative w-[320px] md:w-[380px] h-[220px] 
        bg-white/5 backdrop-blur-xl 
        border border-white/10 rounded-3xl 
        p-8 flex flex-col justify-between
        hover:-translate-y-2 transition-all duration-500 ease-out
        hover:shadow-[0_0_30px_rgba(255,255,255,0.05)]
        flex-shrink-0
        ${cert.border}
      `}
    >
      {/* Hover Glow Background */}
      <div
        className={`absolute inset-0 rounded-3xl opacity-0 transition-opacity duration-500 ${cert.bg}`}
      />

      <div className="relative z-10">
        <div className="flex justify-between items-start mb-6">
          <div className={`p-3 rounded-2xl bg-white/5 border border-white/10 transition-colors duration-300 ${cert.bg}`}>
            <Award className={`w-6 h-6 text-gray-400 transition-colors duration-300 ${cert.color}`} />
          </div>
          <a href={cert.link} className="text-gray-500 hover:text-white transition-colors">
            <ExternalLink size={20} />
          </a>
        </div>

        <h3 className={`text-xl font-bold text-white mb-1 transition-colors duration-300 ${cert.color}`}>
          {cert.title}
        </h3>
      </div>

      <div className="relative z-10 flex justify-between items-end border-t border-white/5 pt-4">
        <span className="text-sm font-medium text-gray-400">{cert.issuer}</span>
        <span className="text-xs font-bold px-2 py-1 rounded bg-white/5 text-gray-500">{cert.date}</span>
      </div>
    </div>
  );
}
