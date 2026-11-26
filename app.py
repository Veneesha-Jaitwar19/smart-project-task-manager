
import streamlit as st
import pandas as pd
from datetime import date

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Smart Project Manager",
    page_icon="📊",
    layout="wide"
)

# ---------------- INITIALIZE DATA ----------------

if "projects" not in st.session_state:
    st.session_state.projects = []

if "tasks" not in st.session_state:
    st.session_state.tasks = []

if "team" not in st.session_state:
    st.session_state.team = []

# ---------------- HELPER FUNCTIONS ----------------

def get_workload(member_name):
    return sum(
        task["Estimated Hours"]
        for task in st.session_state.tasks
        if task["Assigned To"] == member_name
        and task["Status"] != "Completed"
    )


def get_recommendations(required_skill):
    eligible = []

    for member in st.session_state.team:

        workload = get_workload(member["Name"])

        if (
            required_skill in member["Skills"]
            and workload < member["Capacity"]
        ):
            eligible.append({
                "Name": member["Name"],
                "Workload": workload,
                "Capacity": member["Capacity"],
                "Remaining": member["Capacity"] - workload
            })

    # Prefer the person with the lowest workload-to-capacity ratio
    eligible.sort(
        key=lambda person: (
            person["Workload"] / person["Capacity"]
        )
    )

    return eligible


# ---------------- SIDEBAR ----------------

st.sidebar.title("Project Manager")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Projects",
        "Tasks",
        "Team",
        "Task Allocation"
    ]
)

st.title("Smart Project & Task Allocation Manager")
st.caption("Plan projects. Manage teams. Allocate tasks intelligently.")

# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.header("Dashboard Overview")

    total_projects = len(st.session_state.projects)
    total_tasks = len(st.session_state.tasks)
    total_members = len(st.session_state.team)

    completed = sum(
        task["Status"] == "Completed"
        for task in st.session_state.tasks
    )

    overdue = sum(
        task["Deadline"] < date.today()
        and task["Status"] != "Completed"
        for task in st.session_state.tasks
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Projects", total_projects)
    col2.metric("Total Tasks", total_tasks)
    col3.metric("Team Members", total_members)
    col4.metric("Overdue Tasks", overdue)

    st.divider()

    st.subheader("Task Overview")

    if st.session_state.tasks:

        df = pd.DataFrame(st.session_state.tasks)
        st.dataframe(df, use_container_width=True)

    else:
        st.info("Create your first project and task to get started.")

# ---------------- PROJECTS ----------------

elif page == "Projects":

    st.header("Project Management")

    with st.form("project_form"):

        project_name = st.text_input("Project Name")
        client = st.text_input("Client / Department")
        description = st.text_area("Project Description")

        deadline = st.date_input(
            "Project Deadline",
            value=date.today()
        )

        submitted = st.form_submit_button("Create Project")

        if submitted:

            if project_name.strip():

                st.session_state.projects.append({
                    "Project Name": project_name,
                    "Client": client,
                    "Description": description,
                    "Deadline": deadline
                })

                st.success("Project created successfully!")

            else:
                st.error("Please enter a project name.")

    st.divider()
    st.subheader("All Projects")

    if st.session_state.projects:
        st.dataframe(
            pd.DataFrame(st.session_state.projects),
            use_container_width=True
        )
    else:
        st.info("No projects created yet.")

# ---------------- TASKS ----------------

elif page == "Tasks":

    st.header("Task Management")

    if not st.session_state.projects:

        st.warning("Create a project before adding tasks.")

    else:

        project_names = [
            project["Project Name"]
            for project in st.session_state.projects
        ]

        with st.form("task_form"):

            task_name = st.text_input("Task Name")

            selected_project = st.selectbox(
                "Select Project",
                project_names
            )

            skill = st.selectbox(
                "Required Skill",
                [
                    "Python",
                    "Data Annotation",
                    "Research",
                    "Design",
                    "Content Writing",
                    "Management"
                ]
            )

            priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"]
            )

            task_deadline = st.date_input(
                "Task Deadline",
                value=date.today()
            )

            hours = st.number_input(
                "Estimated Hours",
                min_value=1,
                max_value=100,
                value=4
            )

            submitted = st.form_submit_button("Add Task")

            if submitted:

                if task_name.strip():

                    st.session_state.tasks.append({
                        "Task Name": task_name,
                        "Project": selected_project,
                        "Required Skill": skill,
                        "Priority": priority,
                        "Deadline": task_deadline,
                        "Estimated Hours": hours,
                        "Status": "Pending",
                        "Assigned To": "Unassigned"
                    })

                    st.success("Task added successfully!")

                else:
                    st.error("Enter a task name.")

    st.divider()
    st.subheader("All Tasks")

    if st.session_state.tasks:
        st.dataframe(
            pd.DataFrame(st.session_state.tasks),
            use_container_width=True
        )
    else:
        st.info("No tasks available.")

# ---------------- TEAM MANAGEMENT ----------------

elif page == "Team":

    st.header("Team Management")

    with st.form("team_form"):

        st.subheader("Add Team Member")

        name = st.text_input("Team Member Name")

        skills = st.multiselect(
            "Skills",
            [
                "Python",
                "Data Annotation",
                "Research",
                "Design",
                "Content Writing",
                "Management"
            ]
        )

        capacity = st.number_input(
            "Maximum Active Workload (Hours)",
            min_value=1,
            max_value=100,
            value=20
        )

        submitted = st.form_submit_button("Add Team Member")

        if submitted:

            if not name.strip():
                st.error("Enter a team member's name.")

            elif not skills:
                st.error("Select at least one skill.")

            elif any(
                member["Name"].lower() == name.strip().lower()
                for member in st.session_state.team
            ):
                st.error("This team member already exists.")

            else:

                st.session_state.team.append({
                    "Name": name.strip(),
                    "Skills": skills,
                    "Capacity": capacity
                })

                st.success("Team member added successfully!")

    st.divider()

    st.subheader("Team Workload")

    if st.session_state.team:

        team_data = []

        for member in st.session_state.team:

            workload = get_workload(member["Name"])

            team_data.append({
                "Name": member["Name"],
                "Skills": ", ".join(member["Skills"]),
                "Capacity": member["Capacity"],
                "Current Workload": workload,
                "Available Hours": max(
                    0, member["Capacity"] - workload
                )
            })

        st.dataframe(
            pd.DataFrame(team_data),
            use_container_width=True
        )

    else:
        st.info("Add team members to see their workload.")

# ---------------- SMART TASK ALLOCATION ----------------

elif page == "Task Allocation":

    st.header("Smart Task Allocation")

    if not st.session_state.team:

        st.warning("Add team members before allocating tasks.")

    elif not st.session_state.tasks:

        st.warning("Create tasks before allocating them.")

    else:

        unassigned_tasks = [
            task for task in st.session_state.tasks
            if task["Assigned To"] == "Unassigned"
        ]

        if not unassigned_tasks:

            st.success("All tasks have been assigned!")

        else:

            task_options = [
                task["Task Name"] + " | " + task["Project"]
                for task in unassigned_tasks
            ]

            selected_task_label = st.selectbox(
                "Select an unassigned task",
                task_options
            )

            selected_index = task_options.index(
                selected_task_label
            )

            selected_task = unassigned_tasks[selected_index]

            st.subheader("Task Details")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Required Skill",
                selected_task["Required Skill"]
            )

            col2.metric(
                "Priority",
                selected_task["Priority"]
            )

            col3.metric(
                "Estimated Hours",
                selected_task["Estimated Hours"]
            )

            recommendations = get_recommendations(
                selected_task["Required Skill"]
            )

            st.divider()

            st.subheader("Recommended Assignment")

            if recommendations:

                recommended_member = recommendations[0]

                st.success(
                    "Recommended: " + recommended_member["Name"]
                )

                st.write(
                    "Current workload:",
                    recommended_member["Workload"],
                    "hours"
                )

                st.write(
                    "Available capacity:",
                    recommended_member["Remaining"],
                    "hours"
                )

                member_names = [
                    person["Name"]
                    for person in recommendations
                ]

                selected_member = st.selectbox(
                    "Choose team member",
                    member_names,
                    index=0
                )

                if st.button("Confirm Assignment"):

                    for task in st.session_state.tasks:

                        if task is selected_task:
                            task["Assigned To"] = selected_member
                            break

                    st.success(
                        "Task successfully assigned to "
                        + selected_member
                    )

                    st.rerun()

            else:

                st.warning(
                    "No available team member matches this skill "
                    "and has enough remaining capacity."
                )

    st.divider()

    st.subheader("Assignment Overview")

    assigned_tasks = [
        task for task in st.session_state.tasks
        if task["Assigned To"] != "Unassigned"
    ]

    if assigned_tasks:

        st.dataframe(
            pd.DataFrame(assigned_tasks),
            use_container_width=True
        )

    else:
        st.info("No tasks have been assigned yet.")
