"""Build and maintain the translated Chinese dataset table."""

from __future__ import annotations

from collections.abc import Iterable
import re

from psycopg import sql

from ..config import get_settings
from ..db import connect
from ..utils import quote_ident

PRIMARY_TYPE_TRANSLATIONS = {
    "ARSON": "纵火",
    "ASSAULT": "袭击",
    "BATTERY": "殴打",
    "BURGLARY": "入室盗窃",
    "CONCEALED CARRY LICENSE VIOLATION": "隐蔽携枪许可违规",
    "CRIM SEXUAL ASSAULT": "刑事性侵",
    "CRIMINAL DAMAGE": "刑事毁坏",
    "CRIMINAL SEXUAL ASSAULT": "刑事性侵",
    "CRIMINAL TRESPASS": "非法侵入",
    "DECEPTIVE PRACTICE": "欺诈行为",
    "DOMESTIC VIOLENCE": "家庭暴力",
    "GAMBLING": "赌博",
    "HOMICIDE": "凶杀",
    "HUMAN TRAFFICKING": "人口贩运",
    "INTERFERENCE WITH PUBLIC OFFICER": "妨碍公务",
    "INTIMIDATION": "恐吓",
    "KIDNAPPING": "绑架",
    "LIQUOR LAW VIOLATION": "酒类法规违规",
    "MOTOR VEHICLE THEFT": "机动车盗窃",
    "NARCOTICS": "毒品",
    "NON - CRIMINAL": "非刑事",
    "NON-CRIMINAL": "非刑事",
    "NON-CRIMINAL (SUBJECT SPECIFIED)": "非刑事（指定对象）",
    "OBSCENITY": "淫秽行为",
    "OFFENSE INVOLVING CHILDREN": "涉及儿童犯罪",
    "OTHER NARCOTIC VIOLATION": "其他毒品违规",
    "OTHER OFFENSE": "其他违法行为",
    "PROSTITUTION": "卖淫",
    "PUBLIC INDECENCY": "公共猥亵",
    "PUBLIC PEACE VIOLATION": "扰乱公共秩序",
    "RITUALISM": "邪教仪式相关",
    "ROBBERY": "抢劫",
    "SEX OFFENSE": "性犯罪",
    "STALKING": "跟踪骚扰",
    "THEFT": "盗窃",
    "WEAPONS VIOLATION": "武器违规",
}

DESCRIPTION_PHRASE_TRANSLATIONS = {
    "DOMESTIC BATTERY SIMPLE": "家庭殴打（轻微）",
    "MOTOR VEHICLE THEFT": "机动车盗窃",
    "RETAIL THEFT": "零售盗窃",
    "TELEPHONE THREAT": "电话威胁",
    "HARASSMENT BY TELEPHONE": "电话骚扰",
    "HARASSMENT BY ELECTRONIC MEANS": "电子方式骚扰",
    "CREDIT CARD FRAUD": "信用卡欺诈",
    "FRAUD OR CONFIDENCE GAME": "诈骗或骗术",
    "VIOLATE ORDER OF PROTECTION": "违反保护令",
    "POCKET-PICKING": "扒窃",
    "THEFT OF LABOR/SERVICES": "劳务或服务盗窃",
    "RECKLESS CONDUCT": "鲁莽行为",
    "UNLAWFUL POSS OF HANDGUN": "非法持有手枪",
    "UNLAWFUL ENTRY": "非法进入",
    "FORCIBLE ENTRY": "强行进入",
    "TO VEHICLE": "针对车辆",
    "TO PROPERTY": "针对财产",
    "TO LAND": "针对土地",
    "TO RESIDENCE": "针对住宅",
    "FROM BUILDING": "来自建筑物",
    "SOLICIT ON PUBLIC WAY": "在公共道路招揽",
    "SOLICIT NARCOTICS ON PUBLICWAY": "在公共道路招揽毒品交易",
    "ARMED: HANDGUN": "持械：手枪",
    "STRONGARM - NO WEAPON": "徒手抢夺，无武器",
    "AGGRAVATED: HANDGUN": "加重情节：手枪",
    "AGGRAVATED: OTHER DANG WEAPON": "加重情节：其他危险武器",
    "AGGRAVATED:KNIFE/CUTTING INSTR": "加重情节：刀具/切割器具",
    "POSS: CANNABIS 30GMS OR LESS": "持有：大麻 30 克及以下",
    "POSS: CRACK": "持有：快克",
    "POSS: HEROIN(WHITE)": "持有：海洛因（白色）",
    "FINANCIAL IDENTITY THEFT OVER $ 300": "金融身份盗用，金额超过 300 美元",
    "FINANCIAL ID THEFT: OVER $300": "金融身份盗用，金额超过 300 美元",
    "PRO EMP HANDS NO/MIN INJURY": "受保护员工遭徒手侵害，无或轻微伤",
    "$500 AND UNDER": "500 美元及以下",
    "OVER $500": "超过 500 美元",
    "SIMPLE": "轻微",
    "AUTOMOBILE": "汽车",
}

LOCATION_PHRASE_TRANSLATIONS = {
    "PARKING LOT/GARAGE(NON.RESID.)": "停车场/车库（非住宅）",
    "PARKING LOT / GARAGE (NON RESIDENTIAL)": "停车场/车库（非住宅）",
    "RESIDENCE PORCH/HALLWAY": "住宅门廊/走廊",
    "RESIDENTIAL YARD (FRONT/BACK)": "住宅院落（前/后院）",
    "COMMERCIAL / BUSINESS OFFICE": "商业/办公场所",
    "POLICE FACILITY/VEH PARKING LOT": "警务设施/车辆停车场",
    "CHURCH/SYNAGOGUE/PLACE OF WORSHIP": "教堂/犹太会堂/礼拜场所",
    "CHA HALLWAY/STAIRWELL/ELEVATOR": "CHA 走廊/楼梯间/电梯",
    "SCHOOL, PUBLIC, BUILDING": "公立学校建筑",
    "SCHOOL, PUBLIC, GROUNDS": "公立学校场地",
    "VEHICLE NON-COMMERCIAL": "非商业车辆",
    "GROCERY FOOD STORE": "食品杂货店",
    "DEPARTMENT STORE": "百货商店",
    "GAS STATION": "加油站",
    "BAR OR TAVERN": "酒吧或酒馆",
    "CTA PLATFORM": "CTA 站台",
    "CTA TRAIN": "CTA 列车",
    "CTA BUS": "CTA 公交车",
    "CHA PARKING LOT/GROUNDS": "CHA 停车场/场地",
    "CHA APARTMENT": "CHA 公寓",
    "HOTEL/MOTEL": "酒店/汽车旅馆",
    "GOVERNMENT BUILDING/PROPERTY": "政府建筑/财产",
    "AIRPORT/AIRCRAFT": "机场/飞机",
    "DRIVEWAY - RESIDENTIAL": "住宅车道",
    "SMALL RETAIL STORE": "小型零售店",
    "DRUG STORE": "药店",
    "VACANT LOT/LAND": "空置地块/土地",
    "CONVENIENCE STORE": "便利店",
    "HOSPITAL BUILDING/GROUNDS": "医院建筑/场地",
}

GENERAL_TOKEN_TRANSLATIONS = {
    "AGGRAVATED": "加重",
    "AGG": "加重",
    "UNLAWFUL": "非法",
    "FIREARM": "枪械",
    "WEAPON": "武器",
    "WEAPONS": "武器",
    "HANDGUN": "手枪",
    "CHILD": "儿童",
    "CHILDREN": "儿童",
    "DELIVER": "交付",
    "DELIVERY": "运送",
    "INJURY": "伤害",
    "ARMED": "持械",
    "OFFENDER": "嫌疑人",
    "POSS": "持有",
    "POSS:": "持有：",
    "DOMESTIC": "家庭相关",
    "SEXUAL": "性",
    "SEX": "性",
    "HANDS": "徒手",
    "FEET": "脚踢",
    "ABUSE": "虐待",
    "REGISTER": "登记",
    "VIOLATION": "违规",
    "MANUFACTURE": "制造",
    "CANNABIS": "大麻",
    "CRIMINAL": "刑事",
    "DANGEROUS": "危险",
    "POSSESSION": "持有",
    "USE": "使用",
    "HEROIN": "海洛因",
    "SERIOUS": "严重",
    "BIKE": "自行车",
    "SCOOTER": "电动滑板车",
    "VIN": "车辆识别号",
    "SALE": "销售",
    "FINANCIAL": "金融",
    "FAIL": "未履行",
    "KNIFE": "刀具",
    "CUTTING": "切割",
    "INSTRUMENT": "器具",
    "OFFICER": "警务人员",
    "REGISTRATION": "登记",
    "PROTECTED": "受保护",
    "EMPLOYEE": "员工",
    "DUTY": "执勤",
    "MOTOR": "机动车",
    "PROPERTY": "财产",
    "VEHICLE": "车辆",
    "FAMILY": "家庭",
    "IDENTITY": "身份",
    "POLICE": "警察",
    "TRUCK": "卡车",
    "BUS": "公交车",
    "HOME": "住宅",
    "CARD": "卡",
    "DRUG": "毒品",
    "DRUGS": "毒品",
    "ORDER": "命令",
    "OBSCENE": "淫秽",
    "OFFENSE": "违法行为",
    "PUBLIC": "公共",
    "NARCOTICS": "毒品",
    "FRAUD": "欺诈",
    "DELINQUENCY": "违法失范",
    "INDECENT": "猥亵",
    "WHITE": "白色",
    "COCAINE": "可卡因",
    "AMPHETAMINES": "安非他命",
    "BATTERY": "殴打",
    "THEFT": "盗窃",
    "ASSAULT": "袭击",
    "ROBBERY": "抢劫",
    "BURGLARY": "入室盗窃",
    "AUTOMOBILE": "汽车",
    "OTHER": "其他",
    "ATTEMPT": "未遂",
    "NO": "无",
    "MINOR": "轻微",
    "UNDER": "以下",
    "OVER": "超过",
    "TO": "针对",
    "FROM": "来自",
    "BY": "通过",
    "NON": "非",
    "OR": "或",
    "AND": "和",
    "WITH": "伴随",
    "OF": "的",
}

LOCATION_TOKEN_TRANSLATIONS = {
    "BUILDING": "建筑",
    "STREET": "街道",
    "SIDEWALK": "人行道",
    "CHA": "芝加哥住房局",
    "AIRPORT": "机场",
    "CTA": "芝加哥交通局",
    "LOT": "地块",
    "STORE": "商店",
    "SCHOOL": "学校",
    "AREA": "区域",
    "PARKING": "停车",
    "SECURE": "安保",
    "GROUNDS": "场地",
    "COMMERCIAL": "商业",
    "TERMINAL": "航站楼",
    "RESIDENCE": "住宅",
    "GARAGE": "车库",
    "OFFICE": "办公室",
    "STATION": "站点",
    "HOSPITAL": "医院",
    "ELEVATOR": "电梯",
    "HALLWAY": "走廊",
    "HOUSE": "房屋",
    "TRAIN": "列车",
    "YARD": "院落",
    "PRIVATE": "私人",
    "TAVERN": "酒馆",
    "STAIRWELL": "楼梯间",
    "CHURCH": "教堂",
    "WORSHIP": "礼拜",
    "BANK": "银行",
    "PLACE": "场所",
    "UNIVERSITY": "大学",
    "COLLEGE": "学院",
    "PLATFORM": "站台",
    "DRIVEWAY": "车道",
    "EXPRESSWAY": "高速路",
    "FACTORY": "工厂",
    "GAS": "燃气",
    "HOTEL": "酒店",
    "MOTEL": "汽车旅馆",
    "ROOM": "房间",
    "PORCH": "门廊",
    "RETAIL": "零售",
    "SPORTS": "体育",
    "UBER": "优步",
    "LYFT": "来福车",
    "ALLEY": "小巷",
    "APARTMENT": "公寓",
    "BAR": "酒吧",
    "CLUB": "俱乐部",
    "GOVERNMENT": "政府",
    "FACILITY": "设施",
    "PARK": "公园",
    "PROPERTY": "财产",
    "RESIDENTIAL": "住宅",
    "BUSINESS": "商业",
}

BLOCK_TOKEN_TRANSLATIONS = {
    "N": "北",
    "S": "南",
    "E": "东",
    "W": "西",
    "ST": "街",
    "AVE": "大道",
    "AV": "大道",
    "RD": "路",
    "DR": "大道",
    "BLVD": "林荫大道",
    "PL": "广场",
    "PARK": "公园",
    "EXPY": "高速路",
    "TERMINAL": "航站楼",
    "LAKE": "湖",
    "SHORE": "湖岸",
    "BL": "大道",
    "BV": "林荫大道",
}

ADDRESS_PHRASE_TRANSLATIONS = {
    "DR MARTIN LUTHER KING JR": "马丁路德金博士大道",
    "OHARE": "奥黑尔",
}

SEARCH_TEXT_COLUMNS = (
    "primary_type",
    "crime_description",
    "location_description",
    "block",
    "case_number",
    "iucr",
    "fbi_code",
    "beat",
    "district",
    "ward",
    "community_area",
    "year",
)

TRANSLATION_REBUILD_LOCK_ID = 872341905221


def _normalize_spaces(value: str) -> str:
    value = re.sub(r"\s+", " ", value).strip()
    value = re.sub(r"\s+([,:;/)])", r"\1", value)
    value = re.sub(r"([(])\s+", r"\1", value)
    return value


def _replace_phrases(value: str, mapping: dict[str, str]) -> str:
    output = value
    for source, target in sorted(
        mapping.items(), key=lambda item: len(item[0]), reverse=True
    ):
        pattern = re.compile(rf"(?<![A-Z0-9]){re.escape(source)}(?![A-Z0-9])")
        output = pattern.sub(target, output)
    return output


def _replace_tokens(value: str, mapping: dict[str, str]) -> str:
    output = value
    for source, target in sorted(
        mapping.items(), key=lambda item: len(item[0]), reverse=True
    ):
        pattern = re.compile(rf"(?<![A-Z0-9]){re.escape(source)}(?![A-Z0-9])")
        output = pattern.sub(target, output)
    return output


def _translate_generic(
    value: str | None,
    *,
    exact_map: dict[str, str] | None = None,
    phrase_map: dict[str, str] | None = None,
    token_map: dict[str, str] | None = None,
) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    if not normalized:
        return None
    upper = normalized.upper()
    if exact_map and upper in exact_map:
        return exact_map[upper]
    translated = upper
    if phrase_map:
        translated = _replace_phrases(translated, phrase_map)
    if token_map:
        translated = _replace_tokens(translated, token_map)
    return _normalize_spaces(translated)


def translate_primary_type(value: str | None) -> str | None:
    return _translate_generic(value, exact_map=PRIMARY_TYPE_TRANSLATIONS)


def translate_crime_description(value: str | None) -> str | None:
    return _translate_generic(
        value,
        phrase_map=DESCRIPTION_PHRASE_TRANSLATIONS,
        token_map=GENERAL_TOKEN_TRANSLATIONS,
    )


def translate_location_description(value: str | None) -> str | None:
    return _translate_generic(
        value,
        phrase_map=LOCATION_PHRASE_TRANSLATIONS,
        token_map={**GENERAL_TOKEN_TRANSLATIONS, **LOCATION_TOKEN_TRANSLATIONS},
    )


def translate_block(value: str | None) -> str | None:
    return _translate_generic(
        value,
        phrase_map=ADDRESS_PHRASE_TRANSLATIONS,
        token_map=BLOCK_TOKEN_TRANSLATIONS,
    )


def translate_location_text(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    if not normalized:
        return None
    if normalized.startswith("(") and normalized.endswith(")"):
        return normalized
    return translate_block(normalized)


def _safe_identifier(name: str) -> sql.Identifier:
    if not name or "." in name:
        raise ValueError("Unsupported table name")
    return sql.Identifier(name)


def _safe_index_name(name: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_]+", "_", name).strip("_")
    if not normalized:
        raise ValueError("Unsupported index name")
    return normalized[:63]


def _fetch_column_names(conn, table_name: str) -> list[str]:
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = %s
            ORDER BY ordinal_position
            """,
            (table_name,),
        )
        return [row[0] for row in cur.fetchall()]


def _fetch_distinct_values(conn, table_name: str, column_name: str) -> list[str]:
    identifier = _safe_identifier(table_name)
    column = sql.Identifier(column_name)
    with conn.cursor() as cur:
        cur.execute(
            sql.SQL("SELECT DISTINCT {} FROM {} WHERE {} IS NOT NULL").format(
                column, identifier, column
            )
        )
        return [row[0] for row in cur.fetchall() if row[0]]


def _create_temp_mapping_table(
    conn, table_name: str, rows: Iterable[tuple[str, str]]
) -> None:
    with conn.cursor() as cur:
        cur.execute(
            sql.SQL(
                "CREATE TEMP TABLE {} (source TEXT PRIMARY KEY, translated TEXT NOT NULL) ON COMMIT DROP"
            ).format(_safe_identifier(table_name))
        )
        payload = list(rows)
        if not payload:
            return
        with cur.copy(
            sql.SQL("COPY {} (source, translated) FROM STDIN").format(
                _safe_identifier(table_name)
            )
        ) as copy:
            for row in payload:
                copy.write_row(row)


def _build_mapping_rows(values: Iterable[str], translator) -> list[tuple[str, str]]:
    rows: list[tuple[str, str]] = []
    for value in values:
        translated = translator(value)
        rows.append((value, translated or value))
    return rows


def rebuild_translated_table() -> dict[str, object]:
    settings = get_settings()
    source_table = settings.table_name
    translated_table = settings.translated_table_name
    translated_identifier = _safe_identifier(translated_table)
    staging_table = f"{translated_table}__staging"
    staging_identifier = _safe_identifier(staging_table)
    year_index_name = _safe_index_name(f"idx_{translated_table}_year")
    primary_type_index_name = _safe_index_name(f"idx_{translated_table}_primary_type")
    district_index_name = _safe_index_name(f"idx_{translated_table}_district")
    crime_id_index_name = _safe_index_name(f"idx_{translated_table}_crime_id")
    search_text_index_name = _safe_index_name(
        f"idx_{translated_table}_search_text_trgm"
    )

    with connect(settings.database_url) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_advisory_lock(%s)", (TRANSLATION_REBUILD_LOCK_ID,))
        try:
            column_names = _fetch_column_names(conn, source_table)
            if not column_names:
                raise RuntimeError(f"Source table {source_table} does not exist")

            _create_temp_mapping_table(
                conn,
                "tmp_primary_type_map",
                _build_mapping_rows(
                    _fetch_distinct_values(conn, source_table, "primary_type"),
                    translate_primary_type,
                ),
            )
            _create_temp_mapping_table(
                conn,
                "tmp_crime_description_map",
                _build_mapping_rows(
                    _fetch_distinct_values(conn, source_table, "crime_description"),
                    translate_crime_description,
                ),
            )
            _create_temp_mapping_table(
                conn,
                "tmp_location_description_map",
                _build_mapping_rows(
                    _fetch_distinct_values(conn, source_table, "location_description"),
                    translate_location_description,
                ),
            )
            _create_temp_mapping_table(
                conn,
                "tmp_block_map",
                _build_mapping_rows(
                    _fetch_distinct_values(conn, source_table, "block"),
                    translate_block,
                ),
            )
            _create_temp_mapping_table(
                conn,
                "tmp_location_text_map",
                _build_mapping_rows(
                    _fetch_distinct_values(conn, source_table, "location_text"),
                    translate_location_text,
                ),
            )

            select_columns: list[str] = []
            for column in column_names:
                if column == "primary_type":
                    select_columns.append(
                        "COALESCE(pt.translated, c.primary_type) AS primary_type"
                    )
                elif column == "crime_description":
                    select_columns.append(
                        "COALESCE(cd.translated, c.crime_description) AS crime_description"
                    )
                elif column == "location_description":
                    select_columns.append(
                        "COALESCE(ld.translated, c.location_description) AS location_description"
                    )
                elif column == "block":
                    select_columns.append("COALESCE(bl.translated, c.block) AS block")
                elif column == "location_text":
                    select_columns.append(
                        "COALESCE(lt.translated, c.location_text) AS location_text"
                    )
                else:
                    select_columns.append(f"c.{quote_ident(column)}")

            select_columns.extend(
                [
                    "c.primary_type AS primary_type_en",
                    "c.crime_description AS crime_description_en",
                    "c.location_description AS location_description_en",
                    "c.block AS block_en",
                    "c.location_text AS location_text_en",
                    "concat_ws(' ', COALESCE(pt.translated, c.primary_type), COALESCE(cd.translated, c.crime_description), COALESCE(ld.translated, c.location_description), COALESCE(bl.translated, c.block), COALESCE(lt.translated, c.location_text), c.case_number, c.iucr, c.fbi_code, c.beat::text, c.district::text, c.ward::text, c.community_area::text, c.year::text) AS search_text",
                ]
            )

            with conn.cursor() as cur:
                cur.execute(
                    sql.SQL("DROP TABLE IF EXISTS {} CASCADE").format(
                        staging_identifier
                    )
                )
                query = f"""
                    CREATE TABLE {quote_ident(staging_table)} AS
                    SELECT
                        {", ".join(select_columns)}
                    FROM {quote_ident(source_table)} AS c
                    LEFT JOIN tmp_primary_type_map AS pt ON pt.source = c.primary_type
                    LEFT JOIN tmp_crime_description_map AS cd ON cd.source = c.crime_description
                    LEFT JOIN tmp_location_description_map AS ld ON ld.source = c.location_description
                    LEFT JOIN tmp_block_map AS bl ON bl.source = c.block
                    LEFT JOIN tmp_location_text_map AS lt ON lt.source = c.location_text
                """
                cur.execute(query)
                cur.execute(
                    sql.SQL("CREATE INDEX IF NOT EXISTS {} ON {} (year)").format(
                        sql.Identifier(year_index_name), staging_identifier
                    )
                )
                cur.execute(
                    sql.SQL(
                        "CREATE INDEX IF NOT EXISTS {} ON {} (primary_type)"
                    ).format(
                        sql.Identifier(primary_type_index_name), staging_identifier
                    )
                )
                cur.execute(
                    sql.SQL("CREATE INDEX IF NOT EXISTS {} ON {} (district)").format(
                        sql.Identifier(district_index_name), staging_identifier
                    )
                )
                cur.execute(
                    sql.SQL("CREATE INDEX IF NOT EXISTS {} ON {} (crime_id)").format(
                        sql.Identifier(crime_id_index_name), staging_identifier
                    )
                )
                cur.execute(sql.SQL("CREATE EXTENSION IF NOT EXISTS pg_trgm"))
                cur.execute(
                    sql.SQL(
                        "CREATE INDEX IF NOT EXISTS {} ON {} USING GIN (search_text gin_trgm_ops)"
                    ).format(sql.Identifier(search_text_index_name), staging_identifier)
                )
                cur.execute(sql.SQL("ANALYZE {} ").format(staging_identifier))
                cur.execute(
                    sql.SQL("DROP TABLE IF EXISTS {} CASCADE").format(
                        translated_identifier
                    )
                )
                cur.execute(
                    sql.SQL("ALTER TABLE {} RENAME TO {} ").format(
                        staging_identifier, sql.Identifier(translated_table)
                    )
                )
            conn.commit()
        finally:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pg_advisory_unlock(%s)", (TRANSLATION_REBUILD_LOCK_ID,)
                )
            conn.commit()

    return {
        "status": "ok",
        "sourceTable": source_table,
        "translatedTable": translated_table,
        "searchColumns": list(SEARCH_TEXT_COLUMNS),
    }
