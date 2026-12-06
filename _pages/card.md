---
layout: default
title: Visiting Card
permalink: /card/
description: Digital visiting card for Itay Hadas, PhD — Lead Scientist at Magnetic Tides.
nav: false
sitemap: false
---

<div class="visiting-card-wrap">
  <section class="visiting-card" aria-label="Digital visiting card">
    <img
      class="visiting-card__avatar"
      src="{{ '/assets/img/prof_pic.jpg' | relative_url }}"
      alt="Portrait of Itay Hadas"
      width="104"
      height="104"
    >
    <h1 class="visiting-card__name">Itay Hadas, PhD</h1>
    <p class="visiting-card__role">Lead Scientist &middot; Magnetic Tides</p>
    <p class="visiting-card__location">San Francisco Bay Area</p>
    <p class="visiting-card__tagline">
      Neuromodulation and neurophysiology, from mechanism to clinical trial.
    </p>

    <a
      class="visiting-card__primary"
      href="{{ '/assets/itay-hadas.vcf' | relative_url }}"
      download="Itay-Hadas.vcf"
    >
      <i class="fa-solid fa-address-card" aria-hidden="true"></i>
      Save Contact (.vcf)
    </a>

    <ul class="visiting-card__links">
      <li>
        <a class="visiting-card__link" href="mailto:itay.hadas@gmail.com">
          <i class="fa-solid fa-envelope" aria-hidden="true"></i>
          <span>Email</span>
          <span class="visiting-card__sub">itay.hadas@gmail.com</span>
        </a>
      </li>
      <li>
        <a class="visiting-card__link" href="{{ '/' | relative_url }}">
          <i class="fa-solid fa-globe" aria-hidden="true"></i>
          <span>Website</span>
          <span class="visiting-card__sub">itayhadas.github.io</span>
        </a>
      </li>
      <li>
        <a class="visiting-card__link" href="https://www.magnetictides.com" target="_blank" rel="noopener noreferrer">
          <i class="fa-solid fa-building" aria-hidden="true"></i>
          <span>Magnetic Tides</span>
          <span class="visiting-card__sub">magnetictides.com</span>
        </a>
      </li>
      <li>
        <a class="visiting-card__link" href="https://www.linkedin.com/in/itayhadas/" target="_blank" rel="noopener noreferrer">
          <i class="fa-brands fa-linkedin" aria-hidden="true"></i>
          <span>LinkedIn</span>
          <span class="visiting-card__sub">/in/itayhadas</span>
        </a>
      </li>
      <li>
        <a class="visiting-card__link" href="https://scholar.google.com/citations?user=oibb6ccAAAAJ" target="_blank" rel="noopener noreferrer">
          <i class="fa-solid fa-graduation-cap" aria-hidden="true"></i>
          <span>Google Scholar</span>
          <span class="visiting-card__sub">Publications</span>
        </a>
      </li>
      <li>
        <a class="visiting-card__link" href="https://orcid.org/0000-0001-7518-1182" target="_blank" rel="noopener noreferrer">
          <i class="fa-brands fa-orcid" aria-hidden="true"></i>
          <span>ORCID</span>
          <span class="visiting-card__sub">0000-0001-7518-1182</span>
        </a>
      </li>
      <li>
        <a class="visiting-card__link" href="{{ '/assets/pdf/Itay%20Hadas%20CV.pdf' | relative_url }}">
          <i class="fa-solid fa-file-arrow-down" aria-hidden="true"></i>
          <span>Curriculum Vitae</span>
          <span class="visiting-card__sub">PDF</span>
        </a>
      </li>
    </ul>

    <div class="visiting-card__qr">
      <img
        src="{{ '/assets/img/card-qr.png' | relative_url }}"
        alt="QR code linking to https://itayhadas.github.io/card/"
        width="136"
        height="136"
      >
      <p>Scan to open this card</p>
    </div>
  </section>
</div>
