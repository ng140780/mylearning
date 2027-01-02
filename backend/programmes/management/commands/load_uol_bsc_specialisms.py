from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils.text import slugify

from courses.models import Course, LearningResource
from programmes.models import (
    AcademicProgramme,
    ProgrammeNode,
    ProgrammeNodeCourse,
)


LEVEL_4_MODULES = [
    (
        "algorithms-and-data-structures-i",
        "Algorithms and Data Structures I",
        "CM1035",
        "This module will help you to develop your analytical and problem-solving skills through algorithms and data structures.",
    ),
    (
        "computational-mathematics",
        "Computational Mathematics",
        "CM1015",
        "This module helps you hone your skills in thinking abstractly and uses mathematics to solve computing problems.",
    ),
    (
        "discrete-mathematics",
        "Discrete Mathematics",
        "CM1020",
        "This module develops abstract mathematical thinking and provides foundations for computer science.",
    ),
    (
        "fundamentals-of-computer-science",
        "Fundamentals of Computer Science",
        "CM1025",
        "This module introduces the fundamental concepts and theory that underpin computer science.",
    ),
    (
        "how-computers-work",
        "How Computers Work",
        "CM1030",
        "This module helps you understand and interact with computer hardware and software systems.",
    ),
    (
        "introduction-to-programming-i",
        "Introduction to Programming I",
        "CM1005",
        "This module focuses on basic programming techniques, variables, conditionals, functions, loops and interactive graphical programs.",
    ),
    (
        "introduction-to-programming-ii",
        "Introduction to Programming II",
        "CM1010",
        "This module enhances programming skills and introduces more advanced programming concepts.",
    ),
    (
        "web-development",
        "Web Development",
        "CM1040",
        "This module equips you with skills to design and implement dynamic web applications using HTML, CSS, JavaScript and web development frameworks.",
    ),
]

LEVEL_5_MODULES = [
    (
        "object-oriented-programming",
        "Object-Oriented Programming",
        "CM2005",
        "This module provides an object-oriented programming skillset, including classes, objects, inheritance, interfaces, abstraction and polymorphism.",
    ),
    (
        "software-design-and-development",
        "Software Design and Development",
        "CM2010",
        "This module advances software development skills and the systematic design and implementation of software systems.",
    ),
    (
        "programming-with-data",
        "Programming with Data",
        "CM2015",
        "This module shows you how to obtain, process and analyse data using software and programming techniques.",
    ),
    (
        "computer-security",
        "Computer Security",
        "CM2025",
        "This module provides an understanding of the need for computer security and the principles used to protect systems.",
    ),
    (
        "graphics-programming",
        "Graphics Programming",
        "CM2030",
        "This module introduces the programming of graphical systems and interactive visual applications.",
    ),
    (
        "algorithms-and-data-structures-ii",
        "Algorithms and Data Structures II",
        "CM2035",
        "This module provides detailed knowledge of advanced algorithms and data structures.",
    ),
    (
        "databases-networks-and-the-web",
        "Databases, Networks and the Web",
        "CM2040",
        "This module combines database, network and web technologies with practical software development.",
    ),
    (
        "professional-practice-for-computer-scientists",
        "Professional Practice for Computer Scientists",
        "CM2045",
        "This module bridges theoretical computing knowledge and practical professional skills through legal, ethical and sustainability considerations.",
    ),
]

LEVEL_6_MODULES = [
    (
        "data-science",
        "Data Science",
        "CM3005",
        "This module develops a data science skillset for reading, processing and analysing textual and numerical data.",
    ),
    (
        "databases-advanced-data-techniques",
        "Databases and Advanced Data Techniques",
        "CM3010",
        "This module covers SQL and NoSQL databases, data security, open data resources and processing audio and video data.",
    ),
    (
        "machine-learning-neural-networks",
        "Machine Learning and Neural Networks",
        "CM3015",
        "This module covers regression, classification, clustering, matrix completion, pattern recognition and neural networks.",
    ),
    (
        "artificial-intelligence",
        "Artificial Intelligence",
        "CM3020",
        "This module covers search, vision, planning, agent-based software design and decision making under uncertainty.",
    ),
    (
        "virtual-reality",
        "Virtual Reality",
        "CM3025",
        "This module combines VR theory and psychology with practical 3D environment and interaction development.",
    ),
    (
        "games-development",
        "Games Development",
        "CM3030",
        "This module introduces game engines, prototyping, playtesting, documentation and practical game AI systems.",
    ),
    (
        "advanced-web-development",
        "Advanced Web Development",
        "CM3035",
        "This module teaches dynamic, data-driven web applications using databases, front-end frameworks and server-side programming.",
    ),
    (
        "physical-computing-iot",
        "Physical Computing and the Internet of Things",
        "CM3040",
        "This module introduces sensing hardware, analogue and digital interfaces, physics, electronics and interactive physical devices.",
    ),
    (
        "3d-graphics-animation",
        "3D Graphics and Animation",
        "CM3045",
        "This module covers mathematical foundations, graphics pipelines, 3D modelling, animation, physics simulation and shader programming.",
    ),
    (
        "mobile-development",
        "Mobile Development",
        "CM3050",
        "This module covers mobile interface design, data-driven apps, sensors and the mobile development ecosystem.",
    ),
    (
        "interaction-design",
        "Interaction Design",
        "CM3055",
        "This module covers specification, design, prototyping, evaluation and usability engineering for interactive systems.",
    ),
    (
        "natural-language-processing",
        "Natural Language Processing",
        "CM3060",
        "This module provides grounding in rule-based and statistical NLP, text processing, grammars and text classification.",
    ),
    (
        "intelligent-signal-processing",
        "Intelligent Signal Processing",
        "CM3065",
        "This module covers digital signal processing, audio and video signals, time and frequency analysis and live camera movement detection.",
    ),
    (
        "final-project",
        "Final Project",
        "CM3070",
        "This individual project integrates research and software development in computer science or a chosen specialist area.",
    ),
]


SPECIALISMS = [
    (
        "Web and Mobile Development",
        [
            "databases-advanced-data-techniques",
            "advanced-web-development",
            "3d-graphics-animation",
            "mobile-development",
            "interaction-design",
        ],
    ),
    (
        "Virtual Reality",
        [
            "virtual-reality",
            "games-development",
            "3d-graphics-animation",
            "mobile-development",
            "interaction-design",
        ],
    ),
    (
        "Games Development",
        [
            "artificial-intelligence",
            "virtual-reality",
            "games-development",
            "3d-graphics-animation",
            "interaction-design",
        ],
    ),
    (
        "Physical Computing and the Internet of Things",
        [
            "databases-advanced-data-techniques",
            "advanced-web-development",
            "physical-computing-iot",
            "interaction-design",
            "intelligent-signal-processing",
        ],
    ),
    (
        "Data Science",
        [
            "data-science",
            "databases-advanced-data-techniques",
            "machine-learning-neural-networks",
            "advanced-web-development",
            "natural-language-processing",
        ],
    ),
    (
        "Machine Learning and Artificial Intelligence",
        [
            "databases-advanced-data-techniques",
            "machine-learning-neural-networks",
            "artificial-intelligence",
            "intelligent-signal-processing",
            "natural-language-processing",
        ],
    ),
    (
        "User Experience",
        [
            "virtual-reality",
            "advanced-web-development",
            "physical-computing-iot",
            "mobile-development",
            "interaction-design",
        ],
    ),
]

REUSED_COURSE_SLUGS = {
    "web-development": "introduction-to-web-development",
    "algorithms-and-data-structures-i": "algorithms-part-i",
}

MODULE_FOLDER_CODES = {
    "cm1005": ("level-4", "cm-1005-introduction-to-programming-i"),
    "cm1010": ("level-4", "cm-1010-introduction-to-programming-ii"),
    "cm1015": ("level-4", "cm-1015-computational-mathematics"),
    "cm1020": ("level-4", "cm-1020-discrete-mathematics"),
    "cm1025": ("level-4", "cm-1025-fundamentals-of-computer-science"),
    "cm1030": ("level-4", "cm-1030-how-computers-work"),
    "cm1035": ("level-4", "cm-1035-algorithms-and-data-structures-i"),
    "cm1040": ("level-4", "cm-1040-web-development"),
    "cm2005": ("level-5", "cm-2005-object-oriented-programming"),
    "cm2010": ("level-5", "cm-2010-software-design-and-development"),
    "cm2015": ("level-5", "cm-2015-programming-with-data"),
    "cm2025": ("level-5", "cm-2025-computer-security"),
    "cm2030": ("level-5", "cm-2030-graphics-programming"),
    "cm2035": ("level-5", "cm-2035-algorithms-and-data-structures-ii"),
    "cm2040": ("level-5", "cm-2040-databases-networks-and-the-web"),
    "cm2045": ("level-5", "cm-2045-professional-practice-for-computer-scientists"),
    "cm3005": ("level-6", "cm-3005-data-science"),
    "cm3010": ("level-6", "cm-3010-databases-advanced-data-techniques"),
    "cm3015": ("level-6", "cm-3015-machine-learning-neural-networks"),
    "cm3020": ("level-6", "cm-3020-artificial-intelligence"),
    "cm3025": ("level-6", "cm-3025-virtual-reality"),
    "cm3030": ("level-6", "cm-3030-games-development"),
    "cm3035": ("level-6", "cm-3035-advanced-web-development"),
    "cm3040": ("level-6", "cm-3040-physical-computing-iot"),
    "cm3045": ("level-6", "cm-3045-3d-graphics-animation"),
    "cm3050": ("level-6", "cm-3050-mobile-development"),
    "cm3055": ("level-6", "cm-3055-interaction-design"),
    "cm3060": ("level-6", "cm-3060-natural-language-processing"),
    "cm3065": ("level-6", "cm-3065-intelligent-signal-processing"),
    "cm3070": ("level-6", "cm-3070-final-project"),
}


class Command(BaseCommand):
    help = "Load the University of London BSc Computer Science Year 1-3 and specialism hierarchy."

    def handle(self, *args, **options):
        course_by_slug = {}
        all_modules = LEVEL_4_MODULES + LEVEL_5_MODULES + LEVEL_6_MODULES

        with transaction.atomic():
            for slug, title, code, description in all_modules:
                reusable_slug = REUSED_COURSE_SLUGS.get(slug)
                if reusable_slug:
                    reused = Course.objects.filter(slug=reusable_slug).first()
                    if reused:
                        course_by_slug[slug] = reused
                        continue
                course, _ = Course.objects.update_or_create(
                    slug=f"uol-{slug}",
                    defaults={
                        "title": f"{title} ({code})",
                        "short_description": description[:320],
                        "description": description,
                        "difficulty": Course.Difficulty.INTERMEDIATE,
                        "learning_objectives": [],
                        "estimated_duration": 2160,
                        "publication_status": Course.PublicationStatus.PUBLISHED,
                    },
                )
                course_by_slug[slug] = course

            web_course = Course.objects.filter(
                slug="introduction-to-web-development",
                publication_status=Course.PublicationStatus.PUBLISHED,
            ).first()
            course_by_slug["web-development-reusable"] = web_course

            algorithms_course = Course.objects.filter(
                slug="algorithms-part-i",
                publication_status=Course.PublicationStatus.PUBLISHED,
            ).first()
            course_by_slug["algorithms-and-data-structures-i-reusable"] = algorithms_course

            content_type = ContentType.objects.get_for_model(Course)
            for slug, title, code, description in all_modules:
                course = course_by_slug.get(slug)
                if course is None:
                    continue
                resource_title = f"REPL {code} module resources"
                folder = MODULE_FOLDER_CODES.get(code.lower())
                if folder:
                    level_folder, module_folder = folder
                    resource_slug = (
                        "https://github.com/world-class/REPL/blob/master/modules/"
                        f"{level_folder}/{module_folder}/README.md"
                    )
                else:
                    resource_slug = "https://github.com/world-class/REPL"
                LearningResource.objects.update_or_create(
                    title=resource_title,
                    content_type=content_type,
                    object_id=course.id,
                    defaults={
                        "description": f"Student resource links for {title} ({code}) from the University of London REPL.",
                        "resource_type": "link",
                        "external_url": resource_slug,
                        "metadata": {
                            "source": "world-class/REPL",
                            "module_code": code,
                        },
                        "category": "Reference",
                        "tags": ["university-of-london", "computer-science", code.lower()],
                    },
                )

            programme, _ = AcademicProgramme.objects.update_or_create(
                slug="bachelor-computer-science",
                defaults={
                    "title": "Bachelor of Computer Science",
                    "qualification_type": "Bachelor",
                    "description": (
                        "University of London BSc Computer Science programme. "
                        "Year 1 and Year 2 contain the common Level 4 and Level 5 "
                        "modules. Year 3 offers configurable specialisms and a "
                        "final project."
                    ),
                    "learning_objectives": [
                        "Build a broad computer science foundation.",
                        "Complete common Year 1 and Year 2 modules.",
                        "Choose a Year 3 specialism and complete its modules.",
                        "Complete an independent final project.",
                    ],
                    "duration": 36,
                    "publication_status": AcademicProgramme.PublicationStatus.PUBLISHED,
                },
            )

            existing_nodes = ProgrammeNode.objects.filter(programme=programme)
            has_node_progress = any(
                node.learning_progress.exists()
                for node in existing_nodes
            )
            if not has_node_progress:
                existing_nodes.delete()

            year_1 = self._create_node(programme, None, "Year 1", "Year", 0)
            for index, (slug, title, code, description) in enumerate(LEVEL_4_MODULES):
                module_node = self._create_node(
                    programme,
                    year_1,
                    f"{title} ({code})",
                    "Module",
                    index,
                    description,
                )
                reusable_course = (
                    course_by_slug["web-development-reusable"]
                    if slug == "web-development"
                    else course_by_slug["algorithms-and-data-structures-i-reusable"]
                    if slug == "algorithms-and-data-structures-i"
                    else course_by_slug[slug]
                )
                if reusable_course:
                    ProgrammeNodeCourse.objects.update_or_create(
                        node=module_node,
                        course=reusable_course,
                        defaults={"display_order": 0},
                    )

            year_2 = self._create_node(programme, None, "Year 2", "Year", 1)
            for index, (slug, title, code, description) in enumerate(LEVEL_5_MODULES):
                module_node = self._create_node(
                    programme,
                    year_2,
                    f"{title} ({code})",
                    "Module",
                    index,
                    description,
                )
                ProgrammeNodeCourse.objects.update_or_create(
                    node=module_node,
                    course=course_by_slug[slug],
                    defaults={"display_order": 0},
                )

            year_3 = self._create_node(programme, None, "Year 3", "Year", 2)
            choices = self._create_node(
                programme,
                year_3,
                "Choose a Specialism",
                "Specialism Choice",
                0,
                "Select one specialism for Level 6, or study the unbundled Level 6 modules where the programme allows it.",
            )

            for specialism_index, (specialism_name, module_slugs) in enumerate(SPECIALISMS):
                specialism_node = self._create_node(
                    programme,
                    choices,
                    specialism_name,
                    "Specialism",
                    specialism_index,
                    f"{specialism_name} Level 6 pathway.",
                )
                for module_index, module_slug in enumerate(module_slugs):
                    module_data = next(
                        item for item in LEVEL_6_MODULES if item[0] == module_slug
                    )
                    slug, title, code, description = module_data
                    module_node = self._create_node(
                        programme,
                        specialism_node,
                        f"{title} ({code})",
                        "Module",
                        module_index,
                        description,
                    )
                    ProgrammeNodeCourse.objects.update_or_create(
                        node=module_node,
                        course=course_by_slug[module_slug],
                        defaults={"display_order": 0},
                    )

            final_project = course_by_slug["final-project"]
            final_project_node = self._create_node(
                programme,
                year_3,
                "Final Project (CM3070)",
                "Final Project",
                1,
                "Independent project integrating project planning, research, software development and academic writing.",
            )
            ProgrammeNodeCourse.objects.update_or_create(
                node=final_project_node,
                course=final_project,
                defaults={"display_order": 0},
            )

        self.stdout.write(
            self.style.SUCCESS(
                "University of London BSc Computer Science hierarchy is ready."
            )
        )

    @staticmethod
    def _create_node(programme, parent, title, node_type, order, description=""):
        node, _ = ProgrammeNode.objects.update_or_create(
            programme=programme,
            parent=parent,
            title=title,
            defaults={
                "node_type": node_type,
                "description": description,
                "display_order": order,
            },
        )
        return node

    @staticmethod
    def _module_level_folder(slug):
        for level, modules in (
            ("level-4", LEVEL_4_MODULES),
            ("level-5", LEVEL_5_MODULES),
            ("level-6", LEVEL_6_MODULES),
        ):
            if any(item[0] == slug for item in modules):
                return level
        return "level-6"
