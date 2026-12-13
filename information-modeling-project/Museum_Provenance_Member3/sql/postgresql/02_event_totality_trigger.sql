-- PostgreSQL only: total specialization (every EVENT has its subtype row), checked at COMMIT.
CREATE OR REPLACE FUNCTION check_event_subtype() RETURNS trigger LANGUAGE plpgsql AS $$
DECLARE ids INT[]; eid INT; t TEXT; n INT;
BEGIN
  IF TG_OP = 'DELETE' THEN ids := ARRAY[OLD.event_id];
  ELSIF TG_OP = 'UPDATE' THEN ids := ARRAY[OLD.event_id, NEW.event_id];
  ELSE ids := ARRAY[NEW.event_id]; END IF;
  FOREACH eid IN ARRAY ids LOOP
    SELECT event_type INTO t FROM event WHERE event_id = eid;
    IF NOT FOUND THEN CONTINUE; END IF;
    SELECT (SELECT COUNT(*) FROM acquisition WHERE event_id = eid AND t = 'ACQUISITION')
         + (SELECT COUNT(*) FROM loan WHERE event_id = eid AND t = 'LOAN')
         + (SELECT COUNT(*) FROM restoration WHERE event_id = eid AND t = 'RESTORATION') INTO n;
    IF n <> 1 THEN RAISE EXCEPTION 'event % (%) has no matching subtype row', eid, t; END IF;
  END LOOP;
  RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER event_subtype_total AFTER INSERT OR UPDATE ON event
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_event_subtype();
CREATE CONSTRAINT TRIGGER acquisition_subtype_total AFTER UPDATE OR DELETE ON acquisition
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_event_subtype();
CREATE CONSTRAINT TRIGGER loan_subtype_total AFTER UPDATE OR DELETE ON loan
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_event_subtype();
CREATE CONSTRAINT TRIGGER restoration_subtype_total AFTER UPDATE OR DELETE ON restoration
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION check_event_subtype();
