import etl


def test_row_counts_and_total():
    clean, rejected = etl.transform(*etl.extract())
    assert len(clean) == 4930
    assert len(rejected) == 70
    assert clean["amount"].sum() == 67025550


def test_trigger_logs_a_quantity_change(tmp_path):
    orders, products = etl.extract()
    clean, _ = etl.transform(orders, products)
    con = etl.load(clean, products, tmp_path / "test.db")
    con.execute("UPDATE orders SET quantity = 9 WHERE order_id = (SELECT MIN(order_id) FROM orders)")
    assert con.execute("SELECT COUNT(*) FROM order_audit").fetchone()[0] == 1
    con.close()
