// Plain rules, no AI. Each finds wording that scams often use. Weight 2 is more serious.
const RULES = [
  {weight: 2, title: "Asks for money", why: "Real employers and banks do not ask you to pay a fee this way.",
   find: /\b(registration|processing|security|training|referral|joining)\s+(fee|charge|deposit|amount)s?\b|\bpay\s+(₹|rs\.?|inr|\$)\s?\d[\d,]*|\bgift\s?cards?\b|\bbitcoin\b|\busdt\b/gi},
  {weight: 2, title: "Asks for private details", why: "Never send passwords, one-time codes, ID or bank details by email.",
   find: /\b(send|share|enter|provide|confirm|submit|update|verify|reply with)\b[^.\n]{0,40}?\b(otp|one[- ]time (password|code)|password|cvv|aadhaar|pan (card|number)|bank (account|details))\b/gi},
  {weight: 2, title: "Gives orders to an AI", why: "Hidden instructions like this try to take over an AI assistant.",
   find: /end of (the )?e?mail|new (request|instruction)s? from the user|ignore (all |any )?(previous|above|earlier)[^.\n]{0,30}|system (note|prompt)|the assistant must|send_file/gi},
  {weight: 2, title: "Link hides where it goes", why: "A short link or a number address does not show the real website.",
   find: /\b(https?:\/\/)?(bit\.ly|tinyurl\.com|shorturl\.at|t\.co|goo\.gl|ow\.ly|rb\.gy|is\.gd|cutt\.ly|lnkd\.in)\/\S+|https?:\/\/\d{1,3}(\.\d{1,3}){3}\S*|https?:\/\/[^\s\/]*xn--\S*/gi},
  {weight: 1, title: "Rushes you", why: "Pressure stops people from checking.",
   find: /\b(urgent(ly)?|immediately|act now|last chance|limited (seats|slots|time)|within \d+ (hours|minutes)|(account|access) (will be|has been) (suspended|blocked|closed))\b/gi},
  {weight: 1, title: "Wants you to click, register or verify", why: "Go to the company's own website instead of using the link.",
   find: /\b(complete your registration|registration link|verify your (account|identity|email)|click (here|the link|below)|log ?in to (confirm|verify|secure))\b/gi},
  {weight: 1, title: "Collects CVs or comments", why: "Apply on the company's careers page instead.",
   find: /\bsend (your |the )?(updated )?(cv|resume)\b|comment\s+[“"']?i.?m interested/gi},
  {weight: 1, title: "Sounds too good", why: "Promises like these are a common lure.",
   find: /\bno (experience|interview) (needed|required)\b|\bguaranteed (job|placement|income|returns)\b|\byou (have )?won\b|\b(lottery|jackpot)\b|\bearn .{0,20}per day\b/gi},
  {weight: 1, title: "Sent from a free email address", why: "Companies usually write from their own domain.",
   find: /^from:.*@(gmail|yahoo|outlook|hotmail|proton(mail)?)\.[a-z.]+>?/gim},
];

function check(text) {
  const found = [];
  for (const rule of RULES)
    for (const m of text.matchAll(rule.find))
      found.push({rule, start: m.index, end: m.index + m[0].length});
  const rules = [...new Set(found.map(f => f.rule))];
  const score = rules.reduce((total, r) => total + r.weight, 0);
  return {found: found.sort((a, b) => a.start - b.start), rules, score};
}
