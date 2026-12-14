// Degree programs offered in the sign-up and profile forms, grouped as in
// backend/catalog_data.py (a backend test checks the two lists match).
// "Other" lets a student type their own.
export const PROGRAM_GROUPS = [
  {
    group: 'Computing',
    programs: [
      'BS Computer Science',
      'BS Software Engineering',
      'BS Artificial Intelligence',
      'BS Data Science',
      'BS Cyber Security',
      'BS Information Technology',
      'BS Computer Engineering',
    ],
  },
  {
    group: 'Engineering and architecture',
    programs: [
      'BE Electrical Engineering',
      'BE Mechanical Engineering',
      'BE Civil Engineering',
      'BE Chemical Engineering',
      'Bachelor of Architecture',
    ],
  },
  {
    group: 'Business and commerce',
    programs: [
      'BBA',
      'BS Accounting and Finance',
      'BS Economics',
      'BS Commerce',
    ],
  },
  {
    group: 'Sciences and mathematics',
    programs: [
      'BS Mathematics',
      'BS Physics',
      'BS Chemistry',
      'BS Biotechnology',
    ],
  },
  {
    group: 'Health sciences',
    programs: [
      'MBBS',
      'Doctor of Pharmacy (Pharm-D)',
      'BS Nursing',
      'Doctor of Physical Therapy (DPT)',
    ],
  },
  {
    group: 'Social sciences, arts and law',
    programs: [
      'BS Psychology',
      'BS English',
      'BS Media and Communication',
      'BS International Relations',
      'LLB',
    ],
  },
]

export const ACADEMIC_PROGRAMS = [...PROGRAM_GROUPS.flatMap((g) => g.programs), 'Other']

export const isListedProgram = (program) => ACADEMIC_PROGRAMS.includes(program) && program !== 'Other'
