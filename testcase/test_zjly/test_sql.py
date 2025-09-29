from common.Update_Database_Result import Update_Sql_Result
from util_tools.Xxl_Job_Executor import execute_xxl_job

def test_update_database_result():
    execute_xxl_job().update_overdue('SLN7281504076')