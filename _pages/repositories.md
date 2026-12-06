---
layout: page
permalink: /repositories/
title: Repositories
description: Open-source analysis pipelines, clinical trial codebases, and neuroimaging/neurophysiology tools.
nav: true
nav_order: 4
---

{% if site.data.repositories.authored_repos %}

## Authored &amp; Lab Repositories

<div class="row row-cols-1 row-cols-md-2 mt-3">
  {% for repo in site.data.repositories.authored_repos %}
    {% include repository/repo.liquid repository=repo %}
  {% endfor %}
</div>
{% endif %}

{% if site.data.repositories.ecosystem_repos %}

## Open-Source Ecosystem &amp; Tools

<div class="row row-cols-1 row-cols-md-2 mt-3">
  {% for repo in site.data.repositories.ecosystem_repos %}
    {% include repository/repo.liquid repository=repo %}
  {% endfor %}
</div>
{% endif %}
