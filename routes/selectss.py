from flask import Flask, render_template, request
import pymysql

app = Flask(__name__)

# 数据库连接配置
DB_CONFIG = {
    'host': '192.168.1.192',
    'port': 3306,
    'user': 'tyh_app',
    'password': '03fwnEk8AFcm%PyaPE*k',
    'database': 'tyh_app',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}


@app.route('/', methods=['GET', 'POST'])
def index():
    results = []
    if request.method == 'POST':
        search_term = request.form.get('search_term')
        try:
            # 连接数据库
            connection = pymysql.connect(**DB_CONFIG)
            with connection.cursor() as cursor:
                # 执行 SQL 查询，根据用户输入的搜索词进行精准查询
                sql = "SELECT user_id, user_name, mobile, id_card_no, customer_no FROM tb_loan_user_info " \
                      "WHERE user_name = %s OR mobile = %s OR id_card_no = %s OR customer_no = %s"
                cursor.execute(sql, (search_term, search_term, search_term, search_term))
                # 获取查询结果
                results = cursor.fetchall()
        except Exception as e:
            print(f"数据库查询出错: {e}")
        finally:
            if connection:
                connection.close()
    return render_template('index.html', results=results)


if __name__ == '__main__':
    app.run(debug=True)