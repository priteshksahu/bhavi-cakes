/**
 * Bhavi Cakes — edit this file before you publish.
 * Every phone number, link, hour, and map pin on the site is read from here.
 */
export const site = {
  name: "Bhavi Cakes",
  tagline: "Made with love, shared with joy.",

  /**
   * WhatsApp number with country code, digits only.
   * Example for India: "9198XXXXXXXX"
   * Leave "" until you add the real number. Buttons stay on the page,
   * and a click explains that the number still needs to be added.
   */
  whatsapp: "919131355813",

  /** Shown in the contact list. Example: "+91 98XXX XXXXX" */
  phoneDisplay: "9131355813",

  /** Leave "" to hide the email line. */
  email: "",

  /** Full profile URL, or "" to hide the icon. Example: "https://instagram.com/yourhandle" */
  instagram: "https://www.instagram.com/bhavicakes2023?evlk=d2xjcXIwazVpcXli",
  instagramHandle: "@bhavicakes2023",

  /** Full profile URL, or "" to hide. */
  facebook: "",

  hours: "Replies daily, 10:00 AM – 8:00 PM",
  bakingNote:
    "Please contact us a day or two ahead. Large or detailed designs may need more notice.",

  addressTitle: "Our location",
  address:
    "Kailash Nagar, Bhilai, Chhattisgarh. Delivery beyond 50 km is generally unavailable; exceptions may be accepted by prior arrangement and will incur additional charges.",

  /**
   * Place name or address for the Google Map.
   * Example: "Andheri West, Mumbai"
   * Leave "" to show the home-bakery card instead of a pin.
   */
  mapQuery: "",

  /**
   * Optional logo file placed in /public.
   * Example: drop public/logo.png and set this to "logo.png".
   * Leave "" to use the drawn mark in public/logo.svg.
   */
  logo: "logo.png",
};

export function whatsappHref(intent = "order", message = "") {
  const digits = String(site.whatsapp || "").replace(/\D/g, "");
  if (digits.length < 11) return "";

  const messages = {
    order:
      "Hello Bhavi Cakes, I would like to order a custom cake.\n\nOccasion:\nDate needed:\nFlavour:\nWeight:\nEggless, sugar-free, or jaggery:\nTheme, colours, and message:\n",
    explore:
      "Hello Bhavi Cakes, I saw a cake on your website and I would like to order something similar.\n\nWhich cake:\nDate needed:\n",
  };

  const text = message || messages[intent] || messages.order;
  return `https://wa.me/${digits}?text=${encodeURIComponent(text)}`;
}
