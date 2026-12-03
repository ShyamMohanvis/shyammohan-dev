import { useState } from 'react';
import { LINKS, PROFILE } from '../data/content';

const env = import.meta.env;
const EMAILJS = {
  service: env.VITE_EMAILJS_SERVICE_ID,
  template: env.VITE_EMAILJS_TEMPLATE_ID,
  key: env.VITE_EMAILJS_PUBLIC_KEY,
};
const emailJsConfigured = Boolean(EMAILJS.service && EMAILJS.template && EMAILJS.key);
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function validate({ name, email, message }) {
  const errors = {};
  if (name.trim().length < 2 || name.length > 80) errors.name = 'Enter your name (2–80 characters).';
  if (!EMAIL_RE.test(email) || email.length > 120) errors.email = 'Enter a valid email address.';
  if (message.trim().length < 10 || message.length > 2000) errors.message = 'Write a message of 10–2000 characters.';
  return errors;
}

// Sends through EmailJS when its env vars are set at build time, otherwise
// falls back to the visitor's mail client so the form always works.
export default function ContactForm() {
  const [values, setValues] = useState({ name: '', email: '', message: '', company: '' });
  const [errors, setErrors] = useState({});
  const [status, setStatus] = useState({ kind: 'idle', text: '' });

  const set = (key) => (e) => {
    setValues((v) => ({ ...v, [key]: e.target.value }));
    setErrors((er) => ({ ...er, [key]: undefined }));
  };

  const submit = async (e) => {
    e.preventDefault();
    if (values.company) return; // honeypot
    const found = validate(values);
    setErrors(found);
    const first = Object.keys(found)[0];
    if (first) {
      const input = e.currentTarget.elements.namedItem(first);
      requestAnimationFrame(() => input?.focus());
      return;
    }

    setStatus({ kind: 'sending', text: 'Sending…' });
    try {
      if (emailJsConfigured) {
        const { default: emailjs } = await import('@emailjs/browser');
        await emailjs.send(
          EMAILJS.service,
          EMAILJS.template,
          { from_name: values.name.trim(), from_email: values.email.trim(), message: values.message.trim(), to_name: PROFILE.name },
          { publicKey: EMAILJS.key },
        );
        setStatus({ kind: 'ok', text: 'Message sent. Thank you, I will reply soon.' });
        setValues({ name: '', email: '', message: '', company: '' });
      } else {
        const subject = encodeURIComponent(`Portfolio message from ${values.name.trim()}`);
        const body = encodeURIComponent(`${values.message.trim()}\n\n— ${values.name.trim()} (${values.email.trim()})`);
        window.location.href = `mailto:${LINKS.email}?subject=${subject}&body=${body}`;
        setStatus({ kind: 'ok', text: 'Opening your email app with the message ready to send.' });
      }
    } catch {
      setStatus({ kind: 'error', text: `Could not send right now. Email me directly at ${LINKS.email}.` });
    }
  };

  const field = (id, label, props = {}) => (
    <div className="field">
      <label htmlFor={`c-${id}`}>{label}</label>
      {props.rows ? (
        <textarea name={id} id={`c-${id}`} value={values[id]} onChange={set(id)} aria-invalid={Boolean(errors[id])} aria-describedby={errors[id] ? `c-${id}-err` : undefined} {...props} />
      ) : (
        <input name={id} id={`c-${id}`} value={values[id]} onChange={set(id)} aria-invalid={Boolean(errors[id])} aria-describedby={errors[id] ? `c-${id}-err` : undefined} {...props} />
      )}
      {errors[id] && <p className="field__err" id={`c-${id}-err`}>{errors[id]}</p>}
    </div>
  );

  return (
    <form className="form" onSubmit={submit} noValidate>
      {field('name', 'Name', { type: 'text', autoComplete: 'name', maxLength: 80 })}
      {field('email', 'Email', { type: 'email', autoComplete: 'email', maxLength: 120 })}
      {field('message', 'Message', { rows: 4, maxLength: 2000 })}
      <div className="hp" aria-hidden="true">
        <label htmlFor="c-company">Company</label>
        <input id="c-company" tabIndex={-1} autoComplete="off" value={values.company} onChange={set('company')} />
      </div>
      <button type="submit" className="btn btn--solid" disabled={status.kind === 'sending'}>
        {status.kind === 'sending' ? 'Sending…' : 'Send message'}
      </button>
      <p className={`form__status form__status--${status.kind}`} role="status" aria-live="polite">{status.text}</p>
    </form>
  );
}
