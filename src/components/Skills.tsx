"use client";

import { motion } from "framer-motion";
import {
  Code2,
  Server,
  Terminal,
  Database,
  Cpu,
  Globe,
  Layers,
  GitBranch,
  Wrench
} from "lucide-react";

// Skill Data with Icons
const skillCategories = [
  {
    title: "Frontend",
    icon: Code2,
    color: "text-blue-400",
    skills: ["React", "Next.js", "TypeScript", "Tailwind CSS", "Framer Motion", "HTML5/CSS3"]
  },
  {
    title: "Backend",
    icon: Server,
    color: "text-purple-400",
    skills: ["Node.js", "Express.js", "MongoDB", "Firebase", "PostgreSQL", "REST APIs"]
  },
  {
    title: "Tools",
    icon: Wrench,
    color: "text-pink-400",
    skills: ["Git", "GitHub", "Docker", "VS Code", "Postman", "Vercel"]
  }
];

export default function Skills() {
  return (
    <section className="relative z-20 py-24 px-4 md:px-8 lg:px-12" id="skills">
      {/* Background Ambience */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none">
        <div className="absolute top-[20%] right-[10%] w-[500px] h-[500px] bg-blue-600/5 rounded-full blur-[120px]" />
        <div className="absolute bottom-[10%] left-[10%] w-[500px] h-[500px] bg-purple-600/5 rounded-full blur-[100px]" />
      </div>

      <div className="max-w-7xl mx-auto relative z-10">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
          viewport={{ once: true }}
          className="mb-16"
        >
          <h2 className="text-5xl md:text-7xl font-bold text-white mb-6 tracking-tight">
            Technical <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-400">
              Arsenal
            </span>
          </h2>
          <p className="text-xl text-gray-400 max-w-2xl leading-relaxed">
            A comprehensive toolkit enabling the creation of scalable, high-performance web applications.
          </p>
        </motion.div>

        {/* Skills Grid - Restored to 3 columns */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {skillCategories.map((category, idx) => (
            <motion.div
              key={idx}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, delay: idx * 0.1 }}
              viewport={{ once: true }}
              className="glass-card p-8 rounded-3xl flex flex-col h-full"
            >
              <div className="flex items-center gap-4 mb-8">
                <div className={`p-3 rounded-2xl bg-white/5 border border-white/10 ${category.color}`}>
                  <category.icon size={28} />
                </div>
                <h3 className="text-2xl font-bold text-white">{category.title}</h3>
              </div>

              <div className="flex flex-wrap gap-3">
                {category.skills.map((skill, sIdx) => (
                  <motion.div
                    key={sIdx}
                    whileHover={{ scale: 1.05 }}
                    className="px-4 py-2 glass-button rounded-xl text-sm font-medium text-gray-300 hover:text-white hover:border-white/30 cursor-default transition-all"
                  >
                    {skill}
                  </motion.div>
                ))}
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
