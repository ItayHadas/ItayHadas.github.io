// get the ninja-keys element
const ninja = document.querySelector('ninja-keys');

// add the home and posts menu items
ninja.data = [{
    id: "nav-about",
    title: "about",
    section: "Navigation",
    handler: () => {
      window.location.href = "/";
    },
  },{id: "nav-publications",
          title: "publications",
          description: "Peer-reviewed publications, conference abstracts, and dissertation in reverse chronological order.",
          section: "Navigation",
          handler: () => {
            window.location.href = "/publications/";
          },
        },{id: "nav-projects",
          title: "projects",
          description: "Research programs spanning non-invasive brain stimulation clinical trials, TMS-EEG biomarkers, and computational psychiatry.",
          section: "Navigation",
          handler: () => {
            window.location.href = "/projects/";
          },
        },{id: "nav-repositories",
          title: "repositories",
          description: "Open-source analysis pipelines, clinical trial codebases, and neuroimaging/neurophysiology tools.",
          section: "Navigation",
          handler: () => {
            window.location.href = "/repositories/";
          },
        },{id: "nav-cv",
          title: "cv",
          description: "Curriculum vitae — academic, industry, clinical trial, editorial, and publication record.",
          section: "Navigation",
          handler: () => {
            window.location.href = "/cv/";
          },
        },{id: "projects-facial-expression-and-eeg-markers-for-suicidality",
          title: 'Facial Expression and EEG markers for suicidality',
          description: "Facial Action Units and EEG response to suicidality-related words in a behavioral task",
          section: "Projects",handler: () => {
              window.location.href = "/projects/FAU_deliberate/";
            },},{id: "projects-l-dlpfc-sgc-marker-of-depression",
          title: 'L-DLPFC - SGC Marker of Depression',
          description: "Left-Dorsolateral Prefrontal Cortex (DLPFC) - Subgenual anterior Cingulate Cortex (SGC) circuit as a treatment resistant depression response marker in transcranial magnetic stimulation treatment",
          section: "Projects",handler: () => {
              window.location.href = "/projects/L-DLPFC-SGC/";
            },},{id: "projects-circuit-targeted-tms-for-bipolar",
          title: 'Circuit-Targeted TMS for Bipolar',
          description: "Accelerated Intermittent Theta-Burst Stimulation (aiTBS) for Bipolar Depression - A Personalized Brain Circuit-Targeted Intervention",
          section: "Projects",handler: () => {
              window.location.href = "/projects/Milken_bipolar_aitbs/";
            },},{id: "projects-attention-deficit-neurophysiology-and-smartphone-use",
          title: 'Attention Deficit Neurophysiology and Smartphone Use',
          description: "Attention Deficit Neurobiology and Digital Media Influences",
          section: "Projects",handler: () => {
              window.location.href = "/projects/Smart/";
            },},{id: "projects-tms-eeg-methodological-advancement",
          title: 'TMS-EEG Methodological advancement',
          description: "Advancing TMS-EEG Methodologies for Probing Prefrontal Cortical Excitability and Inhibition",
          section: "Projects",handler: () => {
              window.location.href = "/projects/TMSEEG_method/";
            },},{id: "projects-ktmp-for-anhedonia-in-depression",
          title: 'kTMP for Anhedonia in Depression',
          description: "Non-invasive Kilohertz Transcranial Magnetic Perturbation (kTMP) targeting reward circuitry in major depressive disorder (NCT07032428)",
          section: "Projects",handler: () => {
              window.location.href = "/projects/kTMP_anhedonia/";
            },},{id: "projects-oscillatory-and-aperiodic-markers",
          title: 'Oscillatory and Aperiodic Markers',
          description: "Oscillatory and Aperiodic Markers of Convulsive Therapies in Depression",
          section: "Projects",handler: () => {
              window.location.href = "/projects/oscilatory/";
            },},{
        id: 'social-email',
        title: 'email',
        section: 'Socials',
        handler: () => {
          window.open("mailto:%69%74%61%79.%68%61%64%61%73@%67%6D%61%69%6C.%63%6F%6D", "_blank");
        },
      },{
        id: 'social-github',
        title: 'GitHub',
        section: 'Socials',
        handler: () => {
          window.open("https://github.com/itayhadas", "_blank");
        },
      },{
        id: 'social-linkedin',
        title: 'LinkedIn',
        section: 'Socials',
        handler: () => {
          window.open("https://www.linkedin.com/in/itayhadas", "_blank");
        },
      },{
        id: 'social-orcid',
        title: 'ORCID',
        section: 'Socials',
        handler: () => {
          window.open("https://orcid.org/0000-0001-7518-1182", "_blank");
        },
      },{
        id: 'social-scholar',
        title: 'Google Scholar',
        section: 'Socials',
        handler: () => {
          window.open("https://scholar.google.com/citations?user=oibb6ccAAAAJ", "_blank");
        },
      },{
        id: 'social-scopus',
        title: 'Scopus',
        section: 'Socials',
        handler: () => {
          window.open("https://www.scopus.com/authid/detail.uri?authorId=57126119600", "_blank");
        },
      },{
        id: 'social-work',
        title: 'Work',
        section: 'Socials',
        handler: () => {
          window.open("https://www.magnetictides.com", "_blank");
        },
      },{
      id: 'light-theme',
      title: 'Change theme to light',
      description: 'Change the theme of the site to Light',
      section: 'Theme',
      handler: () => {
        setThemeSetting("light");
      },
    },
    {
      id: 'dark-theme',
      title: 'Change theme to dark',
      description: 'Change the theme of the site to Dark',
      section: 'Theme',
      handler: () => {
        setThemeSetting("dark");
      },
    },
    {
      id: 'system-theme',
      title: 'Use system default theme',
      description: 'Change the theme of the site to System Default',
      section: 'Theme',
      handler: () => {
        setThemeSetting("system");
      },
    },];
